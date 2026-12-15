import json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,parse_qs

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.maps=[];self.back=False;self.h1=0;self.tabs=[];self.catalog=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for key in ('href','src','data-contact'):
            if a.get(key):self.links.append(a[key])
        if 'data-map-city' in a:self.maps.append(a['data-map-city'])
        if 'data-site-back' in a:self.back=True
        if 'data-section-tab' in a:self.tabs.append(a.get('data-group'))
        if a.get('id')=='catalog-results':self.catalog=True
        if tag=='h1':self.h1+=1

count=0
def check_wa(url,english=False):
    global count
    p=urlparse(url)
    if 'whatsapp' not in p.netloc and p.netloc!='wa.me':return
    assert p.netloc=='api.whatsapp.com' and p.path=='/send',url
    q=parse_qs(p.query);assert q['phone']==['966567365718']
    message=q['text'][0];lines=message.splitlines()
    assert len(lines)==2,message
    assert (lines[0]=='Hello,' and lines[1].startswith('I would like to ask about ')) if english else (lines[0]=='السلام عليكم ورحمة الله وبركاته' and lines[1].startswith('استفسار عن ')),message
    count+=1

pages=[f for f in DIST.rglob('*.html') if 'review' not in f.relative_to(DIST).parts]
for f in pages:
    if '__qa' in f.parts:continue
    raw=f.read_text();p=Page();p.feed(raw);english='en' in f.relative_to(DIST).parts
    assert p.h1==1,(f,p.h1)
    assert '/refinements.css' in raw and '/catalog-hub.css' in raw and 'data-brand-pause' not in raw
    assert p.back and 'data-local-back' not in raw and 'data-back-top' not in raw,f
    if 'products' in f.parts:
        assert p.catalog and len(p.tabs)==31 and len(set(p.tabs))==31,f
        assert '/catalog.js' in raw and 'product-intro' not in raw and 'part-inquiry' not in raw,f
        assert 'استفسر عن هذه المجموعة' not in raw and 'التفاصيل عند الاستفسار' not in raw,f
        assert raw.count('class="catalog-section-rail"')==1 and 'catalog-family-rail' not in raw,f
        assert 'الأقسام والفلاتر' not in raw and 'data-find-group' not in raw,f
        assert 'catalog-product-summary' in raw and 'part-category' not in raw,f
    if f.parent.name in ('dist','contact','services','about') and f.name!='404.html':
        assert set(p.maps)==({'Riyadh','Dammam','Hail','Jeddah','Madinah'} if english else {'الرياض','الدمام','حائل','جدة','المدينة المنورة'}),f
    for link in p.links:
        check_wa(link,english)
        parsed=urlparse(link)
        if link.startswith('/'):
            target=DIST/parsed.path.lstrip('/')
            if not target.suffix:target=target/'index.html'
            assert target.exists(),(f,link)
data=json.loads((DIST/'catalog-data.json').read_text())
assert len(data['items'])==219 and len(data['groups'])==30
assert all(a.get('description') and a.get('title') for a in data['items'])
for item in data['items']:check_wa(item['contact'])
assert 'فيلم الشركة' not in (DIST/'index.html').read_text()
print(json.dumps({'pages':len([f for f in pages if '__qa' not in f.parts]),'whatsapp_links_checked':count,'map_cities':5,'catalog_images':219,'status':'passed'},ensure_ascii=False))
