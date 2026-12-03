"""发布官网：打包 website → 上传到新版本目录 → 切换 current → 本机检查。

用法（在 E:\\project\\sorxis 下）：
    $env:SORXIS_SSH_PW = '服务器密码'
    python tools/deploy/publish.py
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from remote import connect  # noqa: E402

KEEP = 5
HERE = pathlib.Path(__file__).resolve().parent


def run(c, cmd):
    _, out, err = c.exec_command(cmd, timeout=600)
    code = out.channel.recv_exit_status()
    text = out.read().decode("utf-8", "replace") + err.read().decode("utf-8", "replace")
    if code:
        sys.exit(f"服务器上执行失败（{code}）：{cmd}\n{text}")
    return text


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = subprocess.run([sys.executable, str(HERE / "pack.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    name, ts = res.stdout.split()[0], res.stdout.split()[-1]
    print("打包：", res.stdout.splitlines()[0])

    c = connect()
    try:
        remote_tar = f"/tmp/{name}"
        c.open_sftp().put(str(HERE / "out" / name), remote_tar)
        (HERE / "out" / name).unlink()  # 本地包传完就删，免得越积越多
        print("已上传")
        rel = f"/var/www/sorxis.com/releases/{ts}"
        run(c, f"set -e; mkdir -p {rel}; tar -xzf {remote_tar} -C {rel}; rm -f {remote_tar}; "
               f"find {rel} -type d -exec chmod 755 {{}} +; find {rel} -type f -exec chmod 644 {{}} +; "
               f"ln -sfn {rel} /var/www/sorxis.com/current")
        print("已切换到", rel)
        # 只保留最近几个版本
        run(c, f"cd /var/www/sorxis.com/releases && ls -1 | sort | head -n -{KEEP} | xargs -r rm -rf")
        # 有证书就按 https 检查，没有就按 http
        check = run(c, "if [ -f /etc/letsencrypt/live/sorxis.com/fullchain.pem ]; then "
                       "u='--resolve sorxis.com:443:127.0.0.1 https://sorxis.com'; else "
                       "u='--resolve sorxis.com:80:127.0.0.1 http://sorxis.com'; fi; "
                       "for p in / /corpbuddy/; do curl -s -o /dev/null -w \"$p %{http_code}\\n\" $u$p; done")
        print("服务器本机检查：\n" + check)
        if " 200" not in check:
            sys.exit("检查没通过，请看上面的结果；需要回滚就把 current 指回上一个版本")
    finally:
        c.close()


if __name__ == "__main__":
    main()
