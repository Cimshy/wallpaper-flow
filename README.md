# 壁纸流

一个极简的本地壁纸流：卡片错位叠放，左右滑动切换，全站配色自动跟随当前壁纸主色。

纯单文件 HTML + 本地图片，没有后端、没有账号、没有埋点，所有数据只存在你自己浏览器里。

## 在线地址

- 手机版（可装到桌面，PWA）：https://cimshy.github.io/wallpaper-flow/
- 网页版：https://4mmjhrmx836fk.doubao.link/app/app_17k8jnv30ps

手机端是 PWA，装到桌面后图标启动、全屏无地址栏、可离线。安卓用 Chrome 菜单「安装应用」，iOS 用 Safari「添加到主屏幕」，详见 [手机安装说明.md](./手机安装说明.md)。

## 功能

- 卡片错位叠放，左右拖拽 / 方向键切换
- 动态配色：取当前图缩略像素算主色相，派生整站主题色、背景色、光晕
- 壁纸库抽屉（缩略图网格）、历史记录独立窗口
- 下载原图、上一张、下一条
- 本地导入：文件多选 / 选择文件夹批量导入 / 整页拖拽，图片存 IndexedDB，刷新不丢
- 收藏与浏览状态存 localStorage

## 目录结构

```
壁纸.html              主页面（单文件，含全部样式与逻辑）
x_site/                发布目录：壁纸.html 副本 + pics/ 图片素材 + PWA 清单与 Service Worker
pages/                 GitHub Pages 站点源（index.html + 绝对路径 manifest + sw.js + pics）
手机安装说明.md        安卓 / iOS 装到桌面的步骤
x_wallpapers/          抓图与整理脚本
  anime_fetch.py       动漫图源抓取（Konachan / Yande.re / Safebooru 公开接口）
  anime_clean.py       白底立绘二次筛选
  daily_fetch.py       人像图源抓取（Openverse / Wikimedia，已停用）
  parse_xlsx.py        从 xlsx 里读推文 ID
  fetch_media.py       按推文 ID 取媒体地址
发布.ps1               一键发布：同步 html → 核对素材数 → 整目录发布
版本记录.md            版本台账
versions/              各版本快照，只增不删
安全审查.md            信息安全与合规审查结论
```

## 发布

```powershell
./发布.ps1              # 正式发布
./发布.ps1 -DryRun      # 只预演，不真发
```

发布是整目录上传（`--dir ./x_site`），`pics/` 里的图会随包一起走，不会漏素材。

## 图源说明

图片来自三类渠道：X（推特）推文媒体、公开 booru 图库（仅取 `rating:safe`）、AI 生成。

**版权提示**：X 与 booru 的图片版权归原作者或二创作者，授权状态不明，仅供个人本地使用。若要公开分发，请替换为 AI 生成或 CC0 素材。

抓取脚本只调用公开接口，不绕登录墙、不使用他人账号凭证。
## 许可证

代码与文档采用 MIT。

`x_site/pics/` 下的图片素材不在许可证覆盖范围内，版权归各自原作者所有，仓库中仅作个人使用与功能演示。

## 桌面版（exe）

```powershell
./打包.ps1            # 生成 app\dist\壁纸流.exe
```

双击即可运行：程序内置一个只监听 `127.0.0.1` 的静态服务，再用 Edge / Chrome 的 App 模式窗口打开，没有地址栏和标签页，看起来就是一个独立应用。

- 素材（`x_site\pics`）整包打进 exe，不依赖外部文件
- 浏览器找不到时自动降级用系统默认浏览器打开
- 运行日志：`%LOCALAPPDATA%\BiZhiLiu\launcher.log`
- 浏览器配置独立在 `%LOCALAPPDATA%\BiZhiLiu\profile`，不会污染你日常的 Edge
- 关闭窗口即退出，端口随进程释放

已知限制：依赖系统装好的 Edge 或 Chrome（Windows 10/11 默认自带 Edge），没有自带内核。

## 手机版（PWA）

`pages/` 就是整站，推上去即可更新：起草一个只含站点文件的提交，推到 `gh-pages` 分支，GitHub Pages 会自动重建。

```powershell
git subtree push --prefix pages origin gh-pages   # 或用临时目录 init 后 push -f
```

三个关键点，缺一个就装不上：

- manifest 里 `id` / `start_url` / `scope` / 图标必须写站点自己的绝对地址
- Service Worker 脚本必须同源直出，**不能经过任何重定向**（CDN 重定向会让注册被浏览器拒绝）
- 入口文件叫 `index.html`，`sw.js` 的 SHELL 列表同步包含它

doubao.link 那套托管会重定向静态资源，所以只保留了网页版，安装能力只在 GitHub Pages 上生效。
