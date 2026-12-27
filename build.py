#!/usr/bin/env python3
"""Build the static website locally. No publication, commit, or push."""
from pathlib import Path
import re,subprocess,shutil,sys
root=Path(__file__).resolve().parent
for name in ("build-shell.py","build-news.py","build-shell.py","build-seo.py"):
    subprocess.run([sys.executable,str(root/name)],check=True)
base="https://"+(root/"CNAME").read_text().strip()+"/"
subprocess.run([sys.executable,str(root/"build-sitemap.py"),base],check=True)
(root/"robots.txt").write_text("User-agent: Baiduspider\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: *\nAllow: /\nSitemap: "+base+"sitemap.xml\n")
pages=[p for p in root.glob("*.html") if "<!-- SHARED:header:START -->" in p.read_text()]
runtime=["header.html","footer.html","site.css","site-shell.js","news-data.js","news-lists.js","CNAME",".nojekyll","robots.txt","sitemap.xml","favicon.ico"]
text="\n".join(p.read_text() for p in pages+[root/"site.css",root/"news-data.js"])
assets=[p.name for p in root.iterdir() if p.is_file() and p.suffix in (".png",".svg",".jpg",".jpeg",".webp") and p.name in text]
out=root/"dist";out.mkdir(exist_ok=True)
for n in sorted(set([p.name for p in pages]+runtime+assets)):
    shutil.copy2(root/n,out/n)
print("Built",len(pages),"HTML pages and",len(assets),"image assets to dist. Local build only.")
