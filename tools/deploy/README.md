# 官网发布

以下命令都在仓库根目录下运行。

服务器：阿里云广州，实例 `i-7xv63hmbondq68m8x2y3`，公网 IP 8.166.117.176，Alibaba Cloud Linux 4。
域名 sorxis.com、www.sorxis.com 都解析到这台机器。ai.sorxis.com 在另一台机器上，和这里无关。

## 服务器上的布局

| 路径 | 内容 |
|---|---|
| `/var/www/sorxis.com/releases/<时间>` | 每次发布一个版本目录 |
| `/var/www/sorxis.com/current` | 链接，指向正在用的版本 |
| `/etc/nginx/conf.d/sorxis.com.conf` | 站点配置，内容就是这里的 `sorxis.com.https.conf`（改配置先改这个文件再上传；`sorxis.com.http.conf` 是签证书之前用的 HTTP 版） |
| `/var/www/acme` | 签发和续签证书用的目录 |
| `/opt/certbot`，命令 `certbot` | 证书工具 |

## 以后改了网站怎么发布

先设好服务器密码（向管理员要，不要写进仓库），再执行：

```powershell
$env:SORXIS_SSH_PW = '服务器密码'
python tools/deploy/publish.py
```

脚本会打包网站文件（不含 `tools/` 和 README），上传到新的版本目录，切换 `current`，最后在服务器本机检查首页能打开。旧版本留着，最多保留 5 个。

回滚：把 `current` 指回上一个版本目录即可，nginx 不用重启。

## 预约表单

首页的「提交预约」发到 `https://sorxis.com/api/lead`，由服务器上的接收服务存进 SQLite。

CorpBuddy 页（`/corpbuddy/`）的「申请试用」直接交到 CorpBuddy 的开通申请：`POST https://<系统后台域名>/api/v1/platform/applications`（字段 `company`、`contact`、`mobile`、`note`，隐藏字段 `website`），在 CorpBuddy 系统后台的「开通申请」里查看、通过即开通。

- **地址在哪改**：`assets/js/config.js` 的 `trialApplications`，现在是 `https://console.buddy.sorxis.com/api/v1/platform/applications`。只能是系统后台的域名（CorpBuddy 部署的 `CORPBUDDY_CONSOLE_DOMAIN`），主域名上的 `/api/v1/platform/` 一律回 404；没配地址时表单不提交，提示改用微信或邮件。
- **跨域**：CorpBuddy 部署的入口按 `CORPBUDDY_SITE_ORIGIN`（缺省 `https://sorxis.com`）给这个接口加跨域头；官网换域名时两边一起改。这个接口不受系统后台放行名单（`CORPBUDDY_CONSOLE_ALLOW_FROM`）限制。
- **防刷**：表单里的隐藏字段 `website` 被填了就丢弃；同一 IP 每天的次数由系统后台「系统配置」里的申请上限管。

| 项 | 位置 |
|---|---|
| 查看预约 | https://sorxis.com/leads/ （账号密码在服务器 `/root/sorxis-leads-admin.txt`），页面上可导出 Excel |
| 接收服务 | `/opt/sorxis-leads/app.py`，systemd 服务 `sorxis-leads`，只监听 127.0.0.1:8091；源码在仓库的 `tools/leads/` |
| 数据 | `/var/lib/sorxis-leads/leads.db` |
| 防刷 | nginx 限频：同一 IP 每分钟 6 次；表单里有一个隐藏字段，被填了就当机器人丢弃 |

**新预约推到企业微信群**：2026-11-21 已接通，推到企业微信群「官网预约通知」（全公司 4 人），推送名「官网预约」。地址存在服务器 `/etc/sorxis-leads.env`。要换群时，在新群的「聊天信息 → 消息推送」里添加一个推送，复制它的 Webhook 地址，然后在服务器上执行：

```bash
echo 'WECOM_WEBHOOK=群机器人的地址' > /etc/sorxis-leads.env
chmod 600 /etc/sorxis-leads.env
systemctl restart sorxis-leads
```

**改查看页密码**：

```bash
printf "sorxis:%s\n" "$(openssl passwd -apr1 '新密码')" > /etc/nginx/sorxis-leads.htpasswd
```

改完即生效，不用重启。

## 启用 HTTPS（安全组放行 80、443 之后执行一次）（2026-11-21 已完成）

```powershell
$env:SORXIS_SSH_PW = '服务器密码'
python tools/deploy/enable_https.py
```

它会用 certbot 给 sorxis.com 和 www.sorxis.com 签证书，换上 `sorxis.com.https.conf`（http 和 www 都跳到 https://sorxis.com），并设置自动续签。

## 需要的环境

- Python 3，`pip install paramiko`（发布和远程执行用）
- `remote.py` 默认连 8.166.117.176，密码从环境变量 `SORXIS_SSH_PW` 读。Git Bash 里运行要加 `MSYS_NO_PATHCONV=1`，否则远端路径会被改成 Windows 路径。
