#!/usr/bin/env python3
"""Generate crawlable article pages from news-data.js, retaining the shared shell."""
from pathlib import Path
import re,json,html
root=Path(__file__).resolve().parent
source=(root/"news-data.js").read_text()
articles=json.JSONDecoder().raw_decode(source.split("window.ORIGIN_NEWS = ",1)[1].lstrip())[0]
details=[a for a in articles if a.get("detail")]
template=(root/"news-detail.html").read_text()
pre=template[:template.index("<main")]
post=template[template.index("</main>")+len("</main>"):]
# Drop compatibility query-reader scripts; static pages need no article script.
post=re.sub(r'<script src="news-data.js"></script>\s*<script>.*?</script>','',post,count=1,flags=re.S)
cats={"产品动态":"news-product.html","官方公告":"news-announcements.html","产品指南":"news-guides.html"}
esc=lambda v:html.escape(str(v),quote=True)
def image_markup(image):
    if not image.get("src"):return ""
    columns=int(image.get("columns",1))
    panel=int(image.get("panel",0))
    if columns>1:
        # Category illustration is a sprite; use a visible, labeled crop, not a fake event photo.
        pos=100*panel/(columns-1)
        visual='<div class="article-image-panel" role="img" aria-label="'+esc(image.get("alt","新闻图片"))+'" style="background-image:url(&quot;'+esc(image["src"])+'&quot;);background-size:'+str(columns*100)+'% auto;background-position:'+str(pos)+'% 50%"></div>'
    else:visual='<img src="'+esc(image["src"])+'" alt="'+esc(image.get("alt","新闻图片"))+'" loading="lazy">'
    return '<figure class="article-image">'+visual+('<figcaption>'+esc(image["alt"])+'</figcaption>' if image.get("alt") else "")+'</figure>'
for i,a in enumerate(details):
    assert re.fullmatch(r"[a-z0-9-]+",a["id"])
    title=a["title"]+" - 起源星球"
    head=re.sub(r"<title>.*?</title>",lambda _: "<title>"+esc(title)+"</title>",pre,count=1,flags=re.S)
    head=re.sub(r'<meta name="description" content="[^"]*"\s*/>',lambda _: '<meta name="description" content="'+esc(a["summary"])+'" />',head,count=1)
    head=head.replace('  <meta name="robots" content="noindex,follow" />\n',"")
    category=cats[a["category"]]
    nav="".join('<a href="news-'+esc(details[j]["id"])+'.html">'+label+'：'+esc(details[j]["title"])+'</a>' for j,label in [(i-1,"上一篇"),(i+1,"下一篇")] if 0<=j<len(details))
    main='<main class="news-detail-main"><section class="sub-hero news-detail-hero"><div class="wrapper"><div class="sub-breadcrumb"><a href="index.html">首页</a> / <a href="news.html">新闻动态</a> / <a href="'+category+'">'+esc(a["category"])+'</a> / 详情</div><a class="sub-kicker" href="'+category+'">'+esc(a["category"])+'</a><h1>'+esc(a["title"])+'</h1><p>'+esc(a["dateLabel"])+' · <time datetime="'+esc(a["date"])+'">'+esc(a["date"].replace("-","."))+'</time></p></div></section><section class="sub-content"><div class="wrapper"><article class="news-detail-article"><p class="article-summary">'+esc(a["summary"])+'</p>'+''.join(image_markup(img) for img in a.get("images",[]))+''.join('<p>'+esc(p)+'</p>' for p in a["paragraphs"])+''.join('<section class="article-guide-section"><h2>'+esc(section["title"])+'</h2><p>'+esc(section["paragraph"])+'</p></section>' for section in a.get("sections",[]))+'<a class="sub-btn secondary" href="'+esc(a["link"])+'">'+esc(a["linkLabel"])+' →</a></article><nav class="news-detail-nav" aria-label="新闻详情导航"><a class="sub-btn secondary" href="news.html">← 返回资讯列表</a><div id="articleNeighbors">'+nav+'</div></nav></div></section></main>'
    (root/("news-"+a["id"]+".html")).write_text(head+main+post)

# Pre-render each category from the same ordered data so newly added entries are
# available to crawlers that do not execute JavaScript.
def category_cover(a):
    first=(a.get("images") or [None])[0]
    if not first or not first.get("src"):
        return '<div class="category-list-cover" role="img" aria-label="暂无新闻封面" style="background-image:none"></div>'
    cols=int(first.get("columns",1));panel=int(first.get("panel",0))
    size=str(cols*100)+"% auto" if cols>1 else "cover"
    pos=str(100*panel/(cols-1))+"% 50%" if cols>1 else "center"
    return '<div class="category-list-cover" role="img" aria-label="'+esc(first.get("alt","新闻封面"))+'" style="background-image:url(&quot;'+esc(first["src"])+'&quot;);background-size:'+size+';background-position:'+pos+'"></div>'
def category_row(a):
    title=esc(a["title"])
    if a.get("detail"): title='<a href="news-'+esc(a["id"])+'.html">'+title+'</a>'
    label="发布" if a["dateLabel"]=="发布日期" else "资料整理"
    return '<li><article class="category-list-row">'+category_cover(a)+'<div class="category-list-copy"><h2>'+title+'</h2><p>'+esc(a["summary"])+'</p></div><time class="category-list-date" datetime="'+esc(a["date"])+'">'+label+' · '+esc(a["date"].replace("-","."))+'</time></article></li>'
for category,filename in cats.items():
    p=root/filename
    contents=p.read_text()
    markup='<ul class="category-list" data-news-category="'+category+'">'+''.join(category_row(a) for a in articles if a["category"]==category)+'</ul>'
    contents,count=re.subn(r'<ul class="category-list" data-news-category="'+re.escape(category)+r'">.*?</ul>',lambda _:markup,contents,count=1,flags=re.S)
    if count!=1:raise RuntimeError("Category list missing: "+filename)
    p.write_text(contents)

# Product-guide answers on the main news page: real crawlable article links.
p=root/"news.html"
contents=p.read_text()
guide_rows="".join('<li><a href="news-'+esc(a["id"])+'.html">'+esc(a["title"])+'</a><p>'+esc(a["summary"])+'</p><time datetime="'+esc(a["date"])+'">'+esc(a["date"].replace("-","."))+'</time></li>' for a in articles if a.get("guideFeature") and a.get("detail"))
markup='<!-- GUIDE LINKS START -->\n<section class="sub-content news-practical-guides" aria-label="实用产品指南"><div class="wrapper"><div class="sub-section-head"><h2>实用产品指南</h2><p>围绕企业接单平台选型和实际业务管理的常见问题</p></div><ul class="guide-link-list">'+guide_rows+'</ul><div class="planet-news-more"><a href="news-guides.html">查看全部产品指南 →</a></div></div></section>\n<!-- GUIDE LINKS END -->'
contents,count=re.subn(r"<!-- GUIDE LINKS START -->.*?<!-- GUIDE LINKS END -->",lambda _:markup,contents,count=1,flags=re.S)
if count!=1:raise RuntimeError("Missing product guide block")
p.write_text(contents)

# Refresh logo, canonical and rich metadata after generating article pages.
import subprocess,sys
if (root/"build-seo.py").exists():
    subprocess.run([sys.executable,str(root/"build-seo.py")],check=True)
