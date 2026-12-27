# Static website

纯静态 HTML、CSS 与 JavaScript 网站。

## 本地预览
直接打开 index.html，或使用静态服务器预览。

## 维护
- 修改公共页头、页尾：编辑 header.html、footer.html，执行 python3 build-shell.py。
- 修改资讯：编辑 news-data.js，执行 python3 build-news.py。
- 更新页面元数据：执行 python3 build-seo.py。
- 本地构建：执行 python3 build.py，生成 dist/。

构建命令仅处理本地文件，不自动提交或发布。发布时使用普通 Git 提交和推送，避免强制覆盖历史。
