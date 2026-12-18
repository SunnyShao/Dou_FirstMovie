# 陆遥的电脑 ｜ 2009 年 4 月 17 日 · 内部考据 03

**本批仅供内部比对。含公开报道截图、真实品牌与历史壁纸。未取得入片授权，不进成片。** 按原尺寸查看。两档分别布局，1024 档把私聊左移 26 像素，网窗左移 20 像素。时间为美术试排，随对白排演调整。

|画面|1280 × 800|1024 × 768|核对点|
|---|---|---|---|
|开机|[全图](boot-1280.png)|[全图](boot-1024.png)|微软发布的 XP 开机图，保留比例|
|桌面|[全图](desktop-1280.png)|[全图](desktop-1024.png)|三月票据目录、中文 XP 风格、绿色开始键与单行时钟|
|轻听音乐|[全图](music-1280.png)|[全图](music-1024.png)|01 段，听歌后最小化，去门口前暂停|
|问罗姨|[全图](notes-1280.png)|[全图](notes-1024.png)|03 段，问的是钥匙，答的是门|
|拼音选词|[输入](ime-1280.png)|[输入](ime-1024.png)|选词前，小满最后一句尚未到达|
|OO2009|[全图](oo-1280.png)|[全图](oo-1024.png)|01 段。小满已回敲门暗号，遥的半句还在输入区。右上为好友头像，右下显示同期实机截图的默认秀|
|网窗与摆渡|[全图](web-1280.png)|[全图](web-1024.png)|04 段。经办人给通知标题后再搜。暂拟「松岚棉纺厂　钥匙交接登记须知」，须与聊天和旧帖一致|
|补图 · 开始菜单|[展开](menu-1280.png)|[展开](menu-1024.png)|核对菜单分栏、遮挡与账户图|

## 考据与取舍

- [微软时间线](https://news.microsoft.com/es-xl/linea-del-tiempo-de-windows/) 的启动图与 [Windows Central](https://www.windowscentral.com/custom-windows-xp-virtual-machine-may-not-be-safe-warns-fbi) 刊载的 Bliss 壁纸图用于核对，未验证与原安装盘文件逐字节一致。
- [新浪 2009-12-01](https://tech.sina.com.cn/s/2009-12-01/14071155757.shtml) 的[实机全图](reference/qq09.jpg)右下角原尺寸显示，保留水印。尚未核准 4 月同版或竞品同帧。
- [2009 年 3 月输入法资料](https://www.pconline.com.cn/pcedu/soft/gj/photo/0903/1595054.html)与[原件图四](reference/ime.png)核对双行结构。候选顺序按剧情试排，搜索入口换剧内名称。
- [王姐拍到的墙](IMG_0417.png)以[安化楼报道](https://k.sina.com.cn/article_1400000521_5372500902700xz36.html)所附的[原照片](reference/anhua.jpg)为底图，经 AI 改绘门牌、管道和空墙。剧内名 IMG_0417.JPG。仅作美术定稿参考，不作 2009 年纪实材料。发布前核对来源及改编授权。
- 地址行与标签行参考[同期 IE8 图文](https://www.iplaysoft.com/ie8.html)。首页区域参照[2009 年 4 月 17 日首页存档](https://web.archive.org/web/20090417/http://www.baidu.com/)。剧内地址用保留域 .example，仅显示，不联网。
- [陆遥的梨花](avatar-pear.png)用于开始菜单和个人资料，[小满的雨窗](avatar-rain.png)用于好友、私聊和侧栏。这两张头像沿用已验收素材。系统图标为绘制稿，未核准与原系统完全一致。

## 重出静帧

Windows 本地 Chrome 打开 index.html，地址后加 #boot、#desktop、 #menu、#music、#notes、#ime、#oo 或 #web。按钮仅展示。在本目录运行 npm ci，再运行 node render.cjs 重出验收图。第二版独立安装 puppeteer-core，可通过 CHROME 指定浏览器路径。源文件 ui.js 管内容，ui.css 管布局。
