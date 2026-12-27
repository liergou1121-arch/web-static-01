#!/usr/bin/env python3
"""Apply consistent logo metadata to all actual website pages."""
from pathlib import Path
import html,re,struct,hashlib
root=Path(__file__).resolve().parent
base="https://"+(root/"CNAME").read_text().strip()+"/"
logo="originode-header-logo-blue.png"
raw=(root/logo).read_bytes()
if raw[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Expected original PNG logo")
width,height=struct.unpack(">II",raw[16:24])
url=base+logo
favicon_version=hashlib.sha256((root/"favicon.ico").read_bytes()).hexdigest()[:12]
alt="ORIGINODE 起源节点蓝色品牌标志"
esc=lambda text:html.escape(text,quote=True)
for page in sorted(root.glob("*.html")):
    content=page.read_text()
    if "<!-- SHARED:header:START -->" not in content:continue
    # Remove only the generated block and previously authored canonical link.
    content=re.sub(r"  <!-- SEO LOGO START -->.*?  <!-- SEO LOGO END -->\n","",content,flags=re.S)
    content=re.sub(r'  <link rel="canonical" href="[^"]+" />\n',"",content,count=1)
    title=html.unescape(re.search(r"<title>(.*?)</title>",content,re.S).group(1))
    desc=html.unescape(re.search(r'<meta name="description" content="([^"]*)"',content).group(1))
    canonical=base if page.name=="index.html" else base+page.name
    kind="article" if page.name in ("news-launch.html","news-enterprise.html","news-deployment.html") else "website"
    block=[
      '  <!-- SEO LOGO START -->',
      '  <link rel="canonical" href="'+esc(canonical)+'" />',
      '  <link rel="icon" type="image/x-icon" href="favicon.ico?v='+favicon_version+'" sizes="16x16 32x32 48x48 64x64" />',
      '  <link rel="icon" type="image/png" href="'+logo+'" sizes="'+str(width)+'x'+str(height)+'" />',
      '  <meta property="og:type" content="'+kind+'" />',
      '  <meta property="og:locale" content="zh_CN" />',
      '  <meta property="og:site_name" content="起源星球" />',
      '  <meta property="og:title" content="'+esc(title)+'" />',
      '  <meta property="og:description" content="'+esc(desc)+'" />',
      '  <meta property="og:url" content="'+esc(canonical)+'" />',
      '  <meta property="og:image" content="'+esc(url)+'" />',
      '  <meta property="og:image:secure_url" content="'+esc(url)+'" />',
      '  <meta property="og:image:type" content="image/png" />',
      '  <meta property="og:image:width" content="'+str(width)+'" />',
      '  <meta property="og:image:height" content="'+str(height)+'" />',
      '  <meta property="og:image:alt" content="'+esc(alt)+'" />',
      '  <meta name="twitter:card" content="summary" />',
      '  <meta name="twitter:title" content="'+esc(title)+'" />',
      '  <meta name="twitter:description" content="'+esc(desc)+'" />',
      '  <meta name="twitter:image" content="'+esc(url)+'" />',
      '  <meta name="twitter:image:alt" content="'+esc(alt)+'" />',
      '  <!-- SEO LOGO END -->']
    content=content.replace("</head>","\n".join(block)+"\n</head>",1)
    page.write_text(content)
