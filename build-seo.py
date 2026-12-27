#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply consistent logo metadata to all actual website pages."""
from pathlib import Path
import html,re,struct,hashlib,json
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
SEO_PROFILES = {'index.html': ('起源星球 - 企业级虚拟电商管理系统 | ORIGINODE',
                '起源星球是企业级虚拟电商管理系统，支持代充放单、餐饮代下、卡券寄售与回收，以及接单履约、库存和资金管理，适用于企业搭建数字交易接单平台。',
                ['企业级虚拟电商管理系统', '代充放单系统', '代充接单平台', '餐饮代下系统', '数字交易接单平台', '企业代充放单接单系统', '餐饮代下接单平台搭建', '卡券寄售系统', '卡券回收系统']),
 'features.html': ('数字交易接单管理系统功能 - 起源星球',
                   '了解代充放单、餐饮代下、卡券寄售回收一体化管理，以及接单履约、库存同步、资金结算和多渠道货源对接能力。',
                   ['虚拟商品接单系统', '接单履约管理', '卡券寄售系统', '卡券回收系统', '卡券寄售回收一体化管理系统', '数字交易多渠道订单履约管理']),
 'pricing.html': ('接单系统企业版套餐价格 - 起源星球',
                  '查看起源星球企业版套餐价格与功能，了解代充接单、餐饮代下、虚拟卡券管理及独立部署、多端接入方案。',
                  ['接单系统企业版价格', '代充放单系统企业版', '餐饮代下接单系统套餐', '数字交易接单管理系统', '企业接单系统部署方案']),
 'contact.html': ('接单系统部署与产品咨询 - 起源星球',
                  '联系起源节点科技，咨询起源星球企业级接单系统、产品演示、独立部署、多端接入及渠道货源对接方案。',
                  ['接单系统产品咨询', '代充放单系统演示', '餐饮代下接单平台搭建咨询', '独立部署接单系统咨询']),
 'about.html': ('关于我们 - 起源星球数字交易管理系统',
                '关于广州起源节点科技有限公司与起源星球：面向企业数字交易运营，提供代充放单、卡券业务接单履约管理、独立部署、多端接入及渠道协同能力。',
                ['起源星球', '起源节点', '企业数字交易管理软件', '虚拟商品交易管理系统']),
 'news.html': ('新闻动态与接单系统资讯 - 起源星球',
               '关注起源星球产品动态、官方公告和接单系统产品指南，了解企业版方案咨询、功能发布及独立部署和多端接入。',
               ['接单系统产品动态', '代充放单系统资讯', '数字交易运营指南', '企业接单系统部署资讯']),
 'news-product.html': ('产品动态 - 起源星球接单管理系统',
                       '查看起源星球产品上线、代充放单与餐饮代下等四大场景，以及订单履约、库存和资金管理相关资料。',
                       ['代充放单产品动态', '餐饮代下系统功能', '订单履约管理', '虚拟卡券交易管理']),
 'news-announcements.html': ('企业版官方公告 - 起源星球',
                             '查看起源星球企业版方案咨询及产品介绍，了解接单管理系统的独立部署、货源对接和商务咨询方式。',
                             ['接单系统企业版方案', '代充接单系统产品介绍', '企业数字交易管理咨询', '接单管理软件方案']),
 'news-guides.html': ('接单系统搭建与部署指南 - 起源星球',
                      '了解企业独立部署数字交易接单系统、PC/H5/小程序多端接入、卡券业务运营和多渠道货源对接相关指南。',
                      ['接单平台搭建指南', '独立部署接单系统', 'PC H5 小程序接单系统', '多渠道货源对接的接单管理系统', '虚拟商品接单平台独立部署']),
 'news-detail.html': ('接单系统新闻资讯详情 - 起源星球',
                      '起源星球资讯详情入口，了解产品发布、企业接单管理方案及独立部署与多端接入相关内容。',
                      ['起源星球新闻', '接单管理系统资讯', '企业接单系统方案']),
 'news-launch.html': ('起源星球正式上线 - 数字交易接单管理系统',
                      '起源星球面向卡券寄售、货源管理与交易运营，提供代充放单、餐饮代下、卡券回收等业务的一体化管理。',
                      ['数字交易接单管理系统上线', '代充放单软件', '餐饮代下系统', '卡券寄售管理系统']),
 'news-enterprise.html': ('企业版方案咨询 - 起源星球接单系统',
                          '了解起源星球企业版的数字交易接单管理功能、独立部署、渠道接入与产品演示咨询方式。',
                          ['企业接单管理系统方案', '代充接单系统企业版', '虚拟商品接单系统部署', '企业接单平台演示']),
 'news-deployment.html': ('独立部署与多端接入 - 起源星球接单系统',
                          '起源星球支持企业独立部署、PC/H5/小程序多端覆盖，以及货源渠道对接、订单与库存和资金集中管理。',
                          ['虚拟商品接单平台独立部署', 'PC H5 小程序接单系统', '渠道货源对接', '多渠道货源对接的接单管理系统', '企业多端订单管理']),
 'news-platform-setup.html': ('企业搭建接单平台时应关注哪些功能？ - 起源星球',
                              '企业搭建数字交易接单平台，应先明确业务类型、订单履约、货源库存、资金结算与部署方式，再选择对应的管理系统。',
                              ['企业搭建接单平台', '数字交易接单平台搭建', '虚拟商品接单平台独立部署', '多渠道货源对接的接单管理系统']),
 'news-recharge-fulfillment.html': ('代充放单系统怎么管理接单与履约？ - 起源星球',
                                    '代充放单系统应将任务发布、接单处理、履约跟进和订单状态集中管理，以便企业统一查看交易进度。',
                                    ['代充放单系统', '企业代充放单接单系统', '代充接单平台', '数字交易多渠道订单履约管理']),
 'news-dining-orders.html': ('餐饮代下接单系统适合哪些场景？ - 起源星球',
                             '餐饮代下接单系统适合需要集中记录和跟进餐饮代下订单的企业或运营团队，重点解决订单整理与履约管理需求。',
                             ['餐饮代下系统', '餐饮代下接单平台搭建', '餐饮订单接单管理', '餐饮代下履约管理']),
 'news-card-consignment-recycling.html': ('卡券寄售和卡券回收有什么区别？ - 起源星球',
                                          '卡券寄售侧重委托销售与寄售交易管理，卡券回收侧重对提交的卡券及回收相关订单进行运营管理；两类业务的规则不同。',
                                          ['卡券寄售系统', '卡券回收系统', '卡券寄售回收一体化管理系统', '虚拟卡券运营管理'])}
for page in sorted(root.glob("*.html")):
    content=page.read_text()
    if "<!-- SHARED:header:START -->" not in content:continue
    # Remove only the generated block and previously authored canonical link.
    content=re.sub(r"  <!-- SEO LOGO START -->.*?  <!-- SEO LOGO END -->\n","",content,flags=re.S)
    content=re.sub(r'  <link rel="canonical" href="[^"]+" />\n',"",content,count=1)
    title=html.unescape(re.search(r"<title>(.*?)</title>",content,re.S).group(1))
    desc=html.unescape(re.search(r'<meta name="description" content="([^"]*)"',content).group(1))
    keywords=[]
    if page.name in SEO_PROFILES:
        title,desc,keywords=SEO_PROFILES[page.name]
        content=re.sub(r"<title>.*?</title>",lambda _: "<title>"+esc(title)+"</title>",content,count=1,flags=re.S)
        content=re.sub(r'<meta name="description" content="[^"]*"\s*/>',lambda _: '<meta name="description" content="'+esc(desc)+'" />',content,count=1)
    canonical=base if page.name=="index.html" else base+page.name
    article_data=json.JSONDecoder().raw_decode((root/"news-data.js").read_text().split("window.ORIGIN_NEWS = ",1)[1].lstrip())[0]
    kind="article" if page.name in {"news-"+a["id"]+".html" for a in article_data if a.get("detail")} else "website"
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
    if keywords: block.insert(1,'  <meta name="keywords" content="'+esc(",".join(keywords))+'" />')
    faq=re.findall(r'<h3 data-faq-question>(.*?)</h3><p data-faq-answer>(.*?)</p>',content,re.S)
    if faq:
        data={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":html.unescape(q),"acceptedAnswer":{"@type":"Answer","text":html.unescape(a)}} for q,a in faq]}
        block.insert(-1,'  <script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+'</script>')
    if page.name=="index.html":
        data={"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":base+"#organization","name":"广州起源节点科技有限公司","url":base,"logo":url},{"@type":"WebSite","name":"起源星球","url":base,"publisher":{"@id":base+"#organization"}},{"@type":"SoftwareApplication","name":"起源星球","applicationCategory":"BusinessApplication","url":base,"description":desc,"provider":{"@id":base+"#organization"}}]}
        block.insert(-1,'  <script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+'</script>')
    content=content.replace("</head>","\n".join(block)+"\n</head>",1)
    page.write_text(content)
