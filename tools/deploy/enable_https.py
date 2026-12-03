"""给 sorxis.com 签证书并启用 HTTPS（阿里云安全组放行 80、443 之后执行一次）。

用法（在 E:\\project\\sorxis 下）：
    $env:SORXIS_SSH_PW = '服务器密码'
    python tools/deploy/enable_https.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from remote import connect  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
CONF = "/etc/nginx/conf.d/sorxis.com.conf"


def run(c, cmd, allow_fail=False):
    _, out, err = c.exec_command(cmd, timeout=900)
    code = out.channel.recv_exit_status()
    text = out.read().decode("utf-8", "replace") + err.read().decode("utf-8", "replace")
    if code and not allow_fail:
        sys.exit(f"失败（{code}）：{cmd}\n{text}")
    return code, text


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    c = connect()
    try:
        # 1. 用 HTTP 验证签证书
        code, text = run(c, "certbot certonly --webroot -w /var/www/acme -d sorxis.com -d www.sorxis.com "
                            "--cert-name sorxis.com --agree-tos --register-unsafely-without-email "
                            "--non-interactive --keep-until-expiring", allow_fail=True)
        print(text[-1500:])
        if code:
            sys.exit("签证书失败。多半是外网还访问不到 http://sorxis.com（安全组 80 端口没放行），先确认能打开再重试。")

        # 2. 换上 HTTPS 配置，测试不通过就换回原来的
        run(c, f"cp {CONF} {CONF}.http.bak")
        c.open_sftp().put(str(HERE / "sorxis.com.https.conf"), CONF)
        code, text = run(c, "nginx -t", allow_fail=True)
        if code:
            run(c, f"cp {CONF}.http.bak {CONF}")
            sys.exit("HTTPS 配置没通过检查，已换回 HTTP 配置：\n" + text)
        run(c, "systemctl reload nginx")
        print("已启用 HTTPS")

        # 3. 自动续签：每天两次检查，续签后重载 nginx
        run(c, "cat > /etc/cron.d/certbot-sorxis <<'EOF'\n"
               "17 3,15 * * * root /usr/local/bin/certbot renew --quiet --deploy-hook 'systemctl reload nginx'\n"
               "EOF\nchmod 644 /etc/cron.d/certbot-sorxis")
        print("已设置自动续签")

        _, text = run(c, "for p in / /corpbuddy/; do curl -s -o /dev/null -w \"$p %{http_code}\\n\" "
                         "--resolve sorxis.com:443:127.0.0.1 https://sorxis.com$p; done")
        print("服务器本机检查：\n" + text)
    finally:
        c.close()


if __name__ == "__main__":
    main()
