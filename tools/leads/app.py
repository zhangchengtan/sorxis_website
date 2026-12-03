"""官网预约表单的接收服务（只用 Python 标准库）。

- POST /api/lead      收表单，存进 SQLite；配置了企业微信群机器人的话，顺便推一条消息
- GET  /leads/        查看全部预约（nginx 加了密码，只有自己人能看）
- GET  /leads/export.csv  导出，Excel 可以直接打开

只监听 127.0.0.1，由 nginx 转发。限频也在 nginx 上做。
"""
import csv
import html
import io
import json
import os
import re
import sqlite3
import threading
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DB = os.environ.get("LEADS_DB", "/var/lib/sorxis-leads/leads.db")
PORT = int(os.environ.get("LEADS_PORT", "8091"))
WEBHOOK = os.environ.get("WECOM_WEBHOOK", "").strip()
CST = timezone(timedelta(hours=8))
PHONE = re.compile(r"^1[3-9]\d{9}$")
LIMITS = {"name": 40, "phone": 11, "company": 80, "topic": 60, "note": 1000, "page": 200}
COLUMNS = [("created_at", "提交时间"), ("name", "称呼"), ("phone", "手机号"), ("company", "公司"),
           ("topic", "想了解"), ("note", "留言"), ("page", "来自页面"), ("ip", "IP")]

_lock = threading.Lock()


def db():
    conn = sqlite3.connect(DB)
    conn.execute(
        "create table if not exists leads ("
        "id integer primary key autoincrement, created_at text, name text, phone text, company text, "
        "topic text, note text, page text, ip text, ua text)"
    )
    return conn


def notify(lead):
    if not WEBHOOK:
        return
    lines = [f"**官网新预约**：{lead['name']}（{lead['phone']}）"]
    for key, label in (("company", "公司"), ("topic", "想了解"), ("note", "留言"), ("page", "来自页面")):
        if lead.get(key):
            lines.append(f"> {label}：{lead[key]}")
    body = json.dumps({"msgtype": "markdown", "markdown": {"content": "\n".join(lines)}}).encode()
    try:
        req = urllib.request.Request(WEBHOOK, data=body, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=8).read()
    except Exception as e:  # 推送失败不影响保存
        print("webhook failed:", e, flush=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "sorxis-leads"

    def log_message(self, fmt, *args):
        print(f"{self.headers.get('X-Real-IP') or self.client_address[0]} {fmt % args}", flush=True)

    def send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def fail(self, code, msg):
        self.send(code, json.dumps({"ok": False, "message": msg}, ensure_ascii=False))

    # ---------- 收表单 ----------
    def do_POST(self):
        if self.path.split("?")[0] != "/api/lead":
            return self.fail(404, "没有这个地址")
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > 16384:
            return self.fail(400, "提交的内容不对，请刷新页面后再试")
        try:
            data = json.loads(self.rfile.read(n).decode("utf-8"))
            assert isinstance(data, dict)
        except Exception:
            return self.fail(400, "提交的内容不对，请刷新页面后再试")

        if str(data.get("website") or "").strip():  # 隐藏字段被填了，多半是机器人；装作成功
            return self.send(200, json.dumps({"ok": True}))

        lead = {k: str(data.get(k) or "").strip()[:limit] for k, limit in LIMITS.items()}
        if not lead["name"]:
            return self.fail(400, "请填一下怎么称呼你")
        if not PHONE.match(lead["phone"]):
            return self.fail(400, "请填 11 位手机号，方便我们回电")

        lead["created_at"] = datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S")
        lead["ip"] = self.headers.get("X-Real-IP") or self.client_address[0]
        lead["ua"] = (self.headers.get("User-Agent") or "")[:300]
        with _lock:
            conn = db()
            with conn:
                conn.execute(
                    "insert into leads (created_at, name, phone, company, topic, note, page, ip, ua) "
                    "values (:created_at, :name, :phone, :company, :topic, :note, :page, :ip, :ua)", lead)
            conn.close()
        threading.Thread(target=notify, args=(lead,), daemon=True).start()
        self.send(200, json.dumps({"ok": True}))

    # ---------- 查看与导出 ----------
    def rows(self):
        conn = db()
        conn.row_factory = sqlite3.Row
        rows = conn.execute("select * from leads order by id desc").fetchall()
        conn.close()
        return rows

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/leads/export.csv":
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow([label for _, label in COLUMNS])
            for r in self.rows():
                w.writerow([r[k] for k, _ in COLUMNS])
            name = datetime.now(CST).strftime("sorxis-leads-%Y%m%d.csv")
            return self.send(200, buf.getvalue().encode("utf-8-sig"), "text/csv; charset=utf-8",
                             {"Content-Disposition": f'attachment; filename="{name}"'})
        if path == "/leads/":
            rows = self.rows()
            head = "".join(f"<th>{label}</th>" for _, label in COLUMNS)
            body = "".join(
                "<tr>" + "".join(f"<td>{html.escape(str(r[k] or ''))}</td>" for k, _ in COLUMNS) + "</tr>"
                for r in rows
            ) or f'<tr><td colspan="{len(COLUMNS)}" class="empty">还没有人提交预约。</td></tr>'
            page = PAGE.format(count=len(rows), head=head, body=body)
            return self.send(200, page, "text/html; charset=utf-8")
        return self.fail(404, "没有这个地址")


PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>官网预约｜析源智数</title>
<style>
body {{ margin: 0; padding: 32px clamp(16px, 4vw, 48px); font: 15px/1.6 "Microsoft YaHei", "PingFang SC", sans-serif; color: #1a1d2e; background: #f5f6fa; }}
h1 {{ margin: 0 0 6px; font-size: 22px; }}
.bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 16px; margin-bottom: 20px; color: #5b6075; }}
.bar a {{ padding: 6px 14px; border-radius: 999px; background: #2f6bff; color: #fff; text-decoration: none; font-weight: 700; }}
.wrap {{ overflow-x: auto; background: #fff; border: 1px solid #e3e5ee; border-radius: 12px; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 10px 14px; text-align: left; vertical-align: top; border-bottom: 1px solid #eceef4; }}
th {{ position: sticky; top: 0; background: #fafbfd; font-size: 13px; color: #5b6075; white-space: nowrap; }}
td {{ max-width: 28em; white-space: pre-wrap; word-break: break-word; }}
td:first-child, td:nth-child(3) {{ white-space: nowrap; }}
.empty {{ padding: 40px; text-align: center; color: #8a8fa3; }}
</style></head><body>
<h1>官网预约</h1>
<div class="bar"><span>共 {count} 条，最新的在最上面</span><a href="export.csv">导出 Excel（CSV）</a></div>
<div class="wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
</body></html>"""


if __name__ == "__main__":
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    db().close()
    print(f"listening on 127.0.0.1:{PORT}, db={DB}, webhook={'on' if WEBHOOK else 'off'}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
