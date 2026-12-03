"""在官网服务器上执行命令、上传文件（用密码登录，密码从环境变量 SORXIS_SSH_PW 读，不写进文件）。

用法：
    python tools/deploy/remote.py run "命令"
    python tools/deploy/remote.py put 本地文件 远端路径
"""
import os
import sys

import paramiko

HOST = os.environ.get("SORXIS_SSH_HOST", "8.166.117.176")
USER = os.environ.get("SORXIS_SSH_USER", "root")


def connect():
    pw = os.environ.get("SORXIS_SSH_PW")
    if not pw:
        sys.exit("缺少环境变量 SORXIS_SSH_PW")
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, password=pw, timeout=20, look_for_keys=False, allow_agent=False)
    return c


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    action = sys.argv[1]
    c = connect()
    try:
        if action == "run":
            _, out, err = c.exec_command(sys.argv[2], timeout=600)
            code = out.channel.recv_exit_status()
            sys.stdout.write(out.read().decode("utf-8", "replace"))
            e = err.read().decode("utf-8", "replace")
            if e:
                sys.stdout.write("[stderr]\n" + e)
            sys.stdout.write(f"[exit {code}]\n")
            sys.exit(code)
        elif action == "put":
            sftp = c.open_sftp()
            sftp.put(sys.argv[2], sys.argv[3])
            print("uploaded", sys.argv[2], "->", sys.argv[3], sftp.stat(sys.argv[3]).st_size, "bytes")
        else:
            sys.exit("未知操作：" + action)
    finally:
        c.close()


if __name__ == "__main__":
    main()
