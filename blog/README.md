# 个人静态博客

同名仓库的根 README 继续用于 GitHub 个人介绍，博客独立发布到项目站点的 /3yearsZhuang/ 路径。沿用原 Astro 主题，站点只接收确认公开的内容，正式构建不读取私有草稿目录、历史内容仓或生产数据库。

首页、文章、归档、分类、标签、全文搜索、日历、动态、日记、音乐、相册、追番、书签导航、设备、经历、技能、项目、关于、友链和留言入口都由静态站点提供。留言板指向本仓库的 GitHub Issues。访客站不接收评论或文章提交。站主可在浏览器中编辑、按需同步和发布内容。

## 站点标志

站名在 [personalInfo.ts](overrides/personalInfo.ts) 的 `site.title` 中统一设置。导航栏、首页横幅、浏览器标题和订阅源均使用该名称。

[cat.svg](cat.svg) 是导航栏、手机菜单和站点图标共用的简笔猫。导航栏线条继承当前文字颜色。构建时 [render-icon.mjs](render-icon.mjs) 用主题已有的 Sharp 生成 512 像素的 PNG，供浏览器标签页和社交分享使用。

## 管理入口

在电脑或手机导航栏连续点击猫猫 6 次，或打开[管理入口](https://3yearszhuang.github.io/3yearsZhuang/admin/)。在文章页单击仍会返回首页。请在正式的 HTTPS 管理页核对地址和站主账号。

### 云端编辑

1. 由站主在 GitHub 自行创建短期细粒度令牌。按登录页说明选择 **Only select repositories**，只勾选编辑专用私仓，授予 **Contents → Read and write**，保留自动匹配的 **Metadata → Read-only**。无需授予公开仓、其他私仓、工作流或密钥权限。
2. 在「云端编辑」输入令牌，点击「连接并打开后台」。令牌仅在当前页面内存使用，只发给 GitHub API。刷新、退出、断开或满 8 小时要重新连接。请勿把令牌粘贴到工作流、文章或聊天中。
3. 进入「写文章」或需要编辑的栏目。填好标题、标识和正文后确认出现「已保存 · 本机」。进入「云端与发布」勾选变更，核对标题、路径和正文。切换设备时，在「云端草稿」对照并取回本机。
4. 「保存到云端」将选中的稿件与引用的图片存入私仓。「发布到博客」把选中的本机变更交给构建流程，审核确认后会更新公开博客。进入页面、自动保存、导出和保存到云端都不会发布。发布不会自动清空云端草稿。撤回文章时先移入回收站，再确认发布撤回项。已经公开的内容仍可能存在于 Git 历史中。

遇到版本冲突时先刷新并核对差异。未收到回执时请先查看构建记录与实际博客，避免重复发布。单篇文本上限为 512 KiB，单张静态图片上限为 6 MiB。云端目录的文本总量上限为 8 MiB。单次发布请求含图片编码最多 16 MiB，大批变更请分次发布。

### 本机写作

1. 选择「本机写作」，复制页面生成的校验码，保留这个标签页。登录站主 GitHub 账号后打开 [Z.blog 登录验证](https://github.com/3yearsZhuang/3yearsZhuang/actions/workflows/zblog-verify.yml)，点击 **Run workflow**。保留 `main` 分支，粘贴校验码，再点击 **Run workflow**。只输入本人刚生成的校验码。
2. 在 10 分钟内回到原标签页。页面会自动检查，也可点「检查验证结果」。如已过期先点「更换校验码」。[验证工作流](../.github/workflows/zblog-verify.yml) 只用于确认本机入口，不读写仓库。账号、时间和校验标识等运行信息公开。
3. 可在编辑器导出单篇，或在「备份与导出」下载包含图片、历史和回收站的完整备份。之后也可以在「云端与发布」连接私有工作区。

两种方式都先把本机稿保存在浏览器的 IndexedDB 中。同一来源的页面共享存储，退出不会清除本机稿。请使用可信设备和个人浏览器配置，定期离线备份。

[docs/admin/](../docs/admin/) 只包含管理入口、编辑器资源、许可和可公开读取的内容快照。下文的命令用于原始访客站的独立构建。正式更新请使用配套流程保留导航入口、编辑器及对应的公开快照，避免用独立构建结果覆盖管理功能。

## 搜索

点击导航栏或手机底栏的搜索图标，或按 `⌘ K` / `Ctrl K`。输入前会显示近期公开文章和常用页面。输入后可用 ↑ ↓ 选择，回车打开，Esc 或点击背景关闭。[独立搜索页](search.astro) 也会打开同一浮层，支持用 `/3yearsZhuang/search/?q=TypeScript` 分享结果。关闭后可浏览归档。全文检索使用 Pagefind，索引无法加载时回退到本地文章元数据。

[Search.svelte](Search.svelte) 复用站点导航、搜索逻辑和主题色。修改后重新构建，检查浅色、深色、音乐页和手机布局。输入中文时，确认候选词的回车键应保留在输入法中。

## 音乐

在 [personalInfo.ts](overrides/personalInfo.ts) 的 `music.neteasePlaylistId` 填入公开歌单的数字 ID。播放策略在 [musicPlayerConfig.ts](overrides/musicPlayerConfig.ts)。页面会请求第三方 Meting 接口，依次尝试 api.injahow.cn 和 api.moeyao.cn。打开播放器并点播放后，可在站内切页时续播。进入音乐页会提前加载音源提供的歌词，不会自动播放。点击播放后可查看可视化和同步歌词。

两个接口都未取得有效曲目时，播放器会使用主题自带的两首本地歌曲。若已取得歌单，连续两首曲目无法播放或候选曲目已用尽时也会切换到本地。在线音源有可能只能试听。刷新页面会重新尝试在线歌单。增换本地音频和配图时，请核对分发许可。

## 内容与资料

- [data/](data/) 中的 JSON 提供相册、追番、设备、友链、经历、日记、技能和项目数据。相册图片可放在 `blog/gallery/`。未提供的资料留空，首页封面使用渐变背景。打赏配置留空时不展示收款入口。
- [spec/](spec/) 保存关于、友链和留言板正文。[dynamic/](dynamic/) 保存动态。项目和技术栈取自公开的个人主页。导航、公告、站点开始日期等设置在 [overrides/](overrides/)。
- 更新站点时，直接打开音乐页，检查浅色和深色主题下的下拉菜单及当前页高亮。播放后依次进入「我的 → 关于我」、首页和音乐页，确认播放进度连续。阻止两个在线接口后刷新，应能切换两首本地歌曲。

## 查看博客

在仓库根目录运行以下命令。预览时打开终端打印的本地地址，按 Ctrl+C 停止。

```sh
python3 blog/check.py docs
python3 blog/preview.py
```

`docs/` 是可直接托管的静态站点，包含 HTML、CSS、图片、Pagefind 搜索索引、订阅和站点地图。`docs/api/` 只含预生成的 JSON。保留 `.nojekyll` 和上游许可、署名文件。预览与托管不需要安装 Node 或访问私有仓库。

[静态站点补丁](static.patch) 在公共布局中移除了主题默认页脚。RSS、Atom 和站点地图仍分别通过 `rss.xml`、`atom.xml` 和 `sitemap-index.xml` 提供。

## 写作和更新

在仓库根目录操作。文章和动态都用 UTF-8 编码的 Markdown 文件，每条内容一个文件。仓库公开，草稿、未发布的图片和 Git 历史也可以被访问。请把私密内容留在仓库外。

### 新增文章

在 [posts/](posts/) 新建 `first-note.md`。文件名会成为文章地址的一部分，建议使用小写英文和连字符。此例对应 `/3yearsZhuang/posts/first-note/`。标题和发布日期必填。

```markdown
---
title: 我的第一篇笔记
published: 2026-12-24
description: 记录今天的进展
category: 随笔
tags: [博客, 开发]
---

这里写正文。
```

### 新增动态

在 [dynamic/](dynamic/) 新建 `2026-12-24-01.md`。同一天可以递增末尾序号。时间可写成带时区的完整时间，`+08:00` 表示北京时间。只需填写 `published`，`pinned` 设为 `true` 可置顶。

```markdown
---
published: 2026-12-24T09:30:00+08:00
pinned: false
---

今天更新了博客。
```

文章和动态的图片可放在 `blog/images/`。例如 `blog/images/cat.jpg` 可写为 `![小猫](/3yearsZhuang/images/cat.jpg)`。

### 构建与预览

本站从 `docs/` 发布。只在 GitHub 网页上修改 Markdown 不会重新生成网站。构建需要本地主题 Git 副本、Python 3.12+、Node.js 22.23+ 和 pnpm 11.22.0。构建器会在临时目录导出固定版本并安装锁定的依赖，无需初始化私有文章子模块。

先切到最新的 `main`，写好内容后运行以下命令。将占位路径换成本地主题仓库的根目录。`docs-next` 应为尚不存在的新目录。

```sh
python3 blog/build.py /path/to/local-theme-checkout docs-next
python3 blog/preview.py docs-next
```

打开终端显示的地址，核对首页、文章和动态页。按 Ctrl+C 结束预览。若构建或预览失败，请保留现有的 `docs/`。

### 发布

确认新站点含有管理入口、编辑器、最新公开快照和导航快捷方式后，在 macOS 或 Linux 上把旧站备份到仓库外，再整体替换。将示例文件名改为本次新增的文件，只发布一种内容时删掉另一个路径。若使用了图片，也要暂存对应的源图片。

```sh
python3 blog/check.py docs-next &&
  test -s docs-next/admin/index.html &&
  test -s docs-next/admin/public.json &&
  grep -q '/3yearsZhuang/admin/logo.js' docs-next/index.html &&
  backup=$(mktemp -d) &&
  mv docs "$backup/docs" &&
  mv docs-next docs &&
  echo "旧站备份在 $backup/docs"
git add -- blog/posts/first-note.md blog/dynamic/2026-12-24-01.md
git add -A -- docs
git diff --cached --stat
```

核对暂存清单后提交，保留备份直到线上验证通过。

```sh
git commit -m "发布新文章和动态"
git push origin main
```

## 托管

GitHub Pages 的发布源为 `main` 分支下的 `/docs`，站点前缀为 `/3yearsZhuang/`。根目录 README 与轮换封面的工作流独立保留。发布进度可在仓库的 Actions 页面查看。
