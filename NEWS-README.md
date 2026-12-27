# 本地新闻维护
在 news-data.js 的 window.ORIGIN_NEWS 数组添加资讯：唯一 id、title、summary、category（产品动态 / 官方公告 / 产品指南）、date（YYYY-MM-DD）、dateLabel（发布日期或资料整理日期）。真实正文条目 detail:true，填写 paragraphs 字符串数组、link 与 linkLabel；只有摘要则 detail:false。
images 为按发布顺序排列的图片数组，例如 [{"src":"uploads/example.jpg","alt":"真实图片说明"}]；图片文件放在网站对应相对路径，第一项自动为封面，详情按数组顺序显示所有图片。空数组显示中性占位。现有分类拼图的 columns/panel 为裁切参数，该图仅为分类配图，并非新闻现场图。
纯静态模板，不包含后台上传、实际发布或服务器存储功能。

## 静态资讯与 SEO
修改正文或图片后运行 python3 build-news.py 生成可抓取的独立详情；分类列表在线或本地由 news-data.js 渲染，保留初始 HTML 可读摘要。调整 header.html/footer.html 后运行 python3 build-shell.py 同步静态片段与脚本。所有站内新闻均在本地。部署后使用实际网站根地址运行 python3 build-sitemap.py 实际网址 生成站点地图，再向百度搜索资源平台提交。未知实际部署网址时不预设 canonical、robots 或 sitemap。旧 query 新闻详情作为兼容入口，不纳入搜索索引。参考百度搜索网页标题规范与搜索基础信息设置规范。

新闻详情生成后自动运行 build-seo.py，使用统一品牌Logo元数据。
