from pathlib import Path
import re,json,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
base='https://jimmycmhsieh0801-cloud.github.io/'
files=[p for p in Path('.').rglob('*.html') if '.git' not in p.parts]
tree=ET.parse('sitemap.xml');root=tree.getroot();ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs={e.text for e in root.findall('s:url/s:loc',ns)}
known={urlsplit(x).path.strip('/') for x in locs if urlsplit(x).path.endswith('/') and urlsplit(x).path!='/'}
errors=[]; count=0
class Audit(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.err=[];self.links=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t not in 'area base br col embed hr img input link meta param source track wbr'.split():self.stack.append(t)
 def handle_startendtag(self,t,a):pass
 def handle_endtag(self,t):
  if not self.stack or self.stack[-1]!=t:self.err.append('closing '+t)
  else:self.stack.pop()
for p in files:
 s=p.read_text(encoding='utf-8'); internal=p.name.startswith('google') or p.name=='seo_dashboard.html'
 if not internal:
  expected=base+('' if p.as_posix()=='index.html' else p.as_posix())
  pat=r'<link\b(?=[^>]*\brel=[\"\x27]canonical[\"\x27])[^>]*>'
  tag='<link rel="canonical" href="'+expected+'"/>'
  if re.search(pat,s,re.I):s=re.sub(pat,tag,s,flags=re.I)
  else:s=s.replace('</head>',tag+'</head>')
  if expected not in locs and not re.search(r'<meta[^>]*content=[\"\x27]noindex',s,re.I):
   u=ET.SubElement(root,'{'+ns['s']+'}url');ET.SubElement(u,'{'+ns['s']+'}loc').text=expected;locs.add(expected)
  if s!=p.read_text(encoding='utf-8'):p.write_text(s,encoding='utf-8')
 a=Audit();a.feed(s)
 if not internal and (a.err or a.stack):errors.append([str(p),'html',a.err[:3],a.stack[-4:]])
 for data in re.findall(r'<script[^>]*type=[\"\x27]application/ld\+json[\"\x27][^>]*>(.*?)</script>',s,re.S|re.I):
  try:json.loads(data);count+=1
  except Exception as e:errors.append([str(p),'json',str(e)])
 for href in a.links:
  u=urlsplit(href)
  if u.scheme and not href.startswith(base):continue
  if u.scheme in ('mailto','tel','javascript'):continue
  target=unquote(u.path).lstrip('/') if href.startswith(base) or href.startswith('/') else (p.parent/unquote(u.path)).as_posix()
  if not u.path:continue
  if target.rstrip('/') in known:continue
  if not Path(target).exists():errors.append([str(p),'link',href])
for loc in locs:
 target=urlsplit(loc).path.lstrip('/')
 if target and not Path(target).exists() and target.rstrip('/') not in known:errors.append(['sitemap','missing',loc])
ET.register_namespace('',ns['s']);tree.write('sitemap.xml',encoding='utf-8',xml_declaration=True)
report={'html_pages':len(files),'sitemap_urls':len(locs),'known_subrepos':sorted(known),'json_ld_blocks':count,'errors':errors}
Path('site_audit_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
