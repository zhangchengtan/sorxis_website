# 析源智数官网

https://sorxis.com 的源码。静态站，不用构建。仓库：`git@github.com:zhangchengtan/sorxis_website.git`。

## 仓库里有什么

| 路径 | 内容 |
|---|---|
| `index.html`、`corpbuddy/`、`assets/` | 网站本身，发布到服务器的就是这些 |
| `tools/deploy/` | 发布脚本、HTTPS 脚本、nginx 配置，说明见 `tools/deploy/README.md` |
| `tools/leads/` | 预约表单的接收服务（Python 标准库），部署在服务器上 |
| `tools/website-font/` | 生成标题用的宋体子集 |

`tools/` 和这份 README 不会被发布到网站上（`tools/deploy/pack.py` 会排除）。
服务器密码、表单查看页密码、企业微信推送地址都只在服务器上，不在仓库里，也不要提交进来。

## 本地预览

```powershell
python -m http.server 8790
```

在仓库根目录下运行，然后打开 http://localhost:8790 。直接双击 `index.html` 也能看，但视频和字体在部分浏览器里会被拦。

## 页面和路径

| 路径 | 文件 | 讲什么 |
|---|---|---|
| `/` | `index.html` | 公司首页：主张、全部产品、关于析源智数、联系我们 |
| `/corpbuddy/` | `corpbuddy/index.html` | CorpBuddy 产品页（旧地址 `/nbuddy/` 由 nginx 301 跳到这里） |

首页里所有指向 CorpBuddy 的地方都跳到 `/corpbuddy/`，包括首屏产品一览、主打块、导航和页脚。一键成片、灵枢·绘梦跳到各自的线上地址。CorpBuddy 页导航里的「全部产品」回到首页的产品区，点品牌名回首页。

服务器上的路径区分大小写，所以文件夹用小写 `corpbuddy`；nginx 已把 `/CorpBuddy`、`/corpbuddy` 等写法统一跳到 `/corpbuddy/`。

### 首页版块

| 版块 | 锚点 | 内容 |
|---|---|---|
| 首屏 | `#top` | 「让 AI 在企业里，真正干起活来」，下面是四个产品的一览；CorpBuddy 的说法和演示稿一致 |
| 我们的产品 | `#products` | CorpBuddy 主打块；一键成片、灵枢·绘梦两段宣传片；获客助手（验证中） |
| 关于析源智数 | `#about` | 公司介绍、做什么不做什么、怎么和企业合作（`#ways`）、公司信息 |
| 联系我们 | `#contact` | 预约表单 |

### CorpBuddy 页版块（按市场演示稿的 11 页，线上 https://ai.sorxis.com/p/wSwvPypc2M）

| 版块 | 锚点 | 对应演示稿 |
|---|---|---|
| 首屏 | `#top` | 第 1 页：为你这一家公司配好的一套东西，右边四张卡 |
| 介绍片 | `#film` | （演示稿没有这一节，放的是 CorpBuddy.mp4） |
| 难处 | `#problems` | 第 2 页：五件难处，以前 / 有了 CorpBuddy |
| 哪里不一样 | `#different` | 第 3 页：MIT 95%，试过的 AI / CorpBuddy 四点 |
| 中枢 | `#hub` | 第 4 页：每个人 / 核心中枢 / 现有系统，对人、对公司、对风险 |
| 每个人面前的那一块 | `#roles` | 第 5 页：老板、管理层、员工、管理员 |
| 公司里的一天 | `#day` | 第 6 页：09:00 到 23:10，该谁的事推给谁 |
| 要接的系统 | `#systems` | 第 7 页：以一家模具注塑企业为例 |
| 收到一处 | `#assets` | 第 8 页：业务数据、公司知识、业务规矩 |
| 做事分三类 | `#kinds` | 第 9 页：自己做、问你定、等你点头；右边「它是这样问你的」可以点 |
| 放心交给它 | `#trust` | 第 10 页：六条边界，对事不对人 |
| 三路落地 | `#routes` | 第 11 页：定制、接入 / 改造、已嵌入产品，四个问题 |
| 预约演示 | `#contact` | 申请试用表单，交到 CorpBuddy 的开通申请（见 `tools/deploy/README.md`） |

演示稿改了之后，这一页要跟着改。文案尽量照演示稿原话，方便对外口径一致。

状态标签（已上线、验证中）现在只在首页的产品一览里用；CorpBuddy 页跟演示稿一样，不标状态。

## 上线前要补的

1. **CorpBuddy 宣传视频片尾还是 NBuddy**：`assets/video/corpbuddy.mp4` 用的是 CorpBuddy 宣传片原文件 `CorpBuddy.mp4`（74.6 秒，1280×720，完整）；封面 `poster-corpbuddy.jpg` 取自第 34 秒。但片尾第 72–74 秒的落版写的是「NBuddy 每位员工的 AI 搭档」，拿到改好片尾的版本后直接同名替换。
2. ~~预约表单还没有接收地址~~：2026-11-21 已接上，提交到 `/api/lead`，在 https://sorxis.com/leads/ 查看（见 `tools/deploy/README.md`）。
3. **联系方式**：现在只有邮箱 xy@sorxis.com（取自一键成片）和所在地「福建省福州市晋安区」。有电话、详细地址的话，加到首页的公司信息和联系区。
4. **视频体积**：三个视频合计约 43MB。放 CDN 或对象存储，或者压一版更小的给官网用。页面已设成点了播放才加载，不点不耗流量。
5. **分享到微信时的标题和图**：要的话，补一张 1200×630 的分享图，加上 `og:` 标签。

## 改了文案之后

标题用的是思源宋体子集，只收录了页面里出现的字（会扫描仓库里所有页面）。改了文案后，在仓库根目录下运行：

```powershell
python tools/website-font/subset.py
```

不运行的话，新加的字会退回系统宋体显示，不会出错，只是字形不统一。需要先 `pip install fonttools brotli`；字体原文件（约 11MB）不在仓库里，第一次运行会自动下载。

## 品牌素材放在哪

| 素材 | 文件 | 用在哪 |
|---|---|---|
| logo 图形 | `assets/img/logo-mark.png`（原图裁掉透明边） | 两页导航和页脚，「析源智数」前面 |
| 网页图标 | `assets/img/icon-64.png`、`icon-180.png` | 浏览器标签、手机加到桌面 |
| 微信客服二维码 | `assets/img/qr-wechat-kf.png` | 两页的联系区；手机上另有「打开微信客服」按钮，链接 `https://work.weixin.qq.com/kfid/kfcdd41961e223b0133` |
| 公众号二维码 | `assets/img/qr-wechat-mp.png` | 两页的联系区和页脚 |
| 标语 | 万数有源，智始于析 / Data Has Its Source. Intelligence Begins with Analysis. | 页脚品牌区；首页「关于析源智数」 |

换 logo 或二维码时，用同名文件直接覆盖即可。

## 公司信息

- 福州晋安区析源智数科技有限公司，简称析源智数，英文 Sorxis
- 「析源智创」是析源智数旗下的 AI 宣传制作平台（一键成片所在的平台），宣传片片尾的「析源智创」不用改
- 网站备案号 闽ICP备2026041162号-1（主体备案号是不带「-1」的那个；网站上要挂带「-1」的网站备案号，放在页面底部中间，链接到工信部备案查询）
