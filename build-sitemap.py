#!/usr/bin/env python3
"""Usage: python3 build-sitemap.py https://your-real-domain.example/path/"""
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from xml.sax.saxutils import escape
import sys,re
root=Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit("Provide the real deployed site base URL (including its path).")
base=sys.argv[1].rstrip("/")+"/"
u=urlsplit(base)
if u.scheme not in ("https","http") or not u.netloc or u.query or u.fragment:raise SystemExit("Use a valid deployed HTTP(S) base URL.")
pages=[]
for p in sorted(root.glob("*.html")):
 text=p.read_text()
 if "<!-- SHARED:header:START -->" not in text or 'name="robots" content="noindex,follow"' in text:continue
 pages.append(urljoin(base,"" if p.name=="index.html" else p.name))
(root/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join("<url><loc>"+escape(x)+"</loc></url>\n" for x in pages)+"</urlset>\n")
print("Generated sitemap.xml with",len(pages),"pages; submit at the verified Baidu Search Resource Platform after deployment.")
