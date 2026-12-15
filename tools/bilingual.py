"""Build complete English HTML from the Arabic pages using reviewed translations.

Arabic is the source of truth. Missing translations fail the build; no browser
translation service or extra image/video copies are needed.
"""
import csv
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qs, urlencode

ARABIC = re.compile(r'[\u0600-\u06ff]')
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}


def mirrored_css(css):
    """Mirror layout sides, without mirroring geography, media, icons or logos."""
    css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    output=[];offset=0
    while offset<len(css):
        start=css.find('{',offset)
        if start<0:break
        selector=css[offset:start].strip();depth=1;end=start+1
        while depth and end<len(css):
            depth+=int(css[end]=='{')-int(css[end]=='}');end+=1
        body=css[start+1:end-1];offset=end
        if selector.startswith('@media') or selector.startswith('@supports'):
            content=mirrored_css(body)
            if content:output.append(selector+'{'+content+'}')
            continue
        if selector.startswith('@') or 'brand-' in selector:continue
        declarations={};resets={}
        for declaration in body.split(';'):
            if ':' not in declaration:continue
            prop,value=map(str.strip,declaration.split(':',1))
            if re.search(r'(^|-)(left|right)($|-)',prop):
                flipped=re.sub(r'left|right',lambda m:'right' if m[0]=='left' else 'left',prop)
                resets[prop]='auto' if prop in ('left','right') else '0'
                declarations[flipped]=value
            elif prop in ('text-align','float') and value in ('right','left'):
                declarations[prop]='left' if value=='right' else 'right'
        if declarations:
            rules=';'.join(k+':'+v for k,v in (resets|declarations).items())
            output.append(','.join('html[dir=ltr] '+s.strip() for s in selector.split(','))+'{'+rules+'}')
    return ''.join(output)


def build(root, dist, base):
    def rows(path):
        with path.open() as f:
            return list(csv.DictReader(f, delimiter='\t'))
    dictionary = {r['arabic']:r['english'] for r in rows(root/'content/i18n/en.tsv')}
    original = {r['id']:r for r in rows(root/'content/product-details.tsv')}
    products = {r['id']:r for r in rows(root/'content/i18n/products-en.tsv')}
    assert set(products)==set(original), 'English translations must cover every catalogue image'
    for key, row in products.items():
        assert row['title'].strip() and row['description'].strip()
        for field in ('title','description'):
            dictionary.setdefault(original[key][field], row[field])
    missing = set()

    def translate(value):
        if not value or not ARABIC.search(value):return value
        core=value.strip()
        if core in dictionary:
            return value[:len(value)-len(value.lstrip())]+dictionary[core]+value[len(value.rstrip()):]
        if ' | ' in core:return ' | '.join(translate(x) for x in core.split(' | '))
        if core.startswith('عرض تفاصيل '):
            title, ref=core.removeprefix('عرض تفاصيل ').rsplit('، ',1)
            return 'View '+translate(title)+', '+ref
        if core.startswith('عرض فرع '):return 'View '+translate(core.removeprefix('عرض فرع '))+' branch'
        if core.startswith('عدد الصور: '):return 'Images: '+core.removeprefix('عدد الصور: ')
        if re.fullmatch(r'\d+ أقسام',core):return core.split()[0]+' categories'
        if core.startswith('فرع '):return translate(core.removeprefix('فرع '))+' branch'
        if core.startswith('خدمة '):return translate(core.removeprefix('خدمة '))
        if core.startswith('السلام عليكم ورحمة الله وبركاته\nاستفسار عن '):
            subject=core.split('\nاستفسار عن ',1)[1]
            subject=subject.replace(' (مرجع الصورة: ',' (Image reference: ')
            match=re.match(r'(.+?)( \(Image reference: RT-[A-Z0-9-]+\))$',subject)
            subject=translate(match[1])+match[2] if match else translate(subject)
            return 'Hello,\nI would like to ask about '+subject
        missing.add(core)
        return value

    def whatsapp(url):
        parts=urlsplit(url)
        if parts.netloc!='api.whatsapp.com':return url
        query=parse_qs(parts.query,keep_blank_values=True)
        if 'text' in query:query['text']=[translate(query['text'][0])]
        return urlunsplit(parts._replace(query=urlencode(query,doseq=True)))

    def local_url(value):
        if not value:return value
        if value.startswith('https://api.whatsapp.com/'):return whatsapp(value)
        p=urlsplit(value)
        if p.netloc and p.netloc!=urlsplit(base).netloc:return value
        if p.path.startswith('/assets/') or p.path.endswith(('.css','.js','.json','.png','.jpg','.webp','.woff2','.mp4')):return value
        if p.scheme in ('mailto','tel') or not p.path.startswith('/'):return value
        if p.path.startswith('/review/'):return value
        return urlunsplit(p._replace(path='/en'+p.path))

    class EnglishHTML(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=False);self.out=[];self.script=None;self.svg_depth=0;self.svg_names=[]
        def handle_decl(self,value):self.out.append('<!'+value+'>')
        def handle_comment(self,value):self.out.append('<!--'+value+'-->')
        def handle_starttag(self,tag,attrs):
            # SVG is foreign content: preserve its case-sensitive attributes and
            # self-closing shapes. HTML serialization must not nest those shapes.
            if tag=='svg' or self.svg_depth:
                if tag=='svg':self.svg_depth+=1
                self.svg_names.append(re.match(r'<([^\s/>]+)',self.get_starttag_text())[1])
                self.out.append(self.get_starttag_text())
                return
            attrs=dict(attrs)
            if tag=='html':attrs.update(lang='en',dir='ltr')
            if tag=='script':self.script=attrs.get('type','script')
            for key,value in list(attrs.items()):
                if value is None:continue
                if key in ('href','action','data-contact','data-fallback'):value=local_url(value)
                elif key in ('content','alt','title','placeholder','aria-label','data-title','data-description','data-family-label','data-map-city','data-branch-city','data-city'):value=translate(value)
                elif key=='style':value=value.replace('direction:rtl','direction:ltr')
                if key=='content' and attrs.get('property')=='og:url':value=local_url(value)
                if key=='content' and attrs.get('property')=='og:locale':value='en_GB'
                attrs[key]=value
            self.out.append('<'+tag+''.join(' '+k+('="'+html.escape(v,quote=True)+'"' if v is not None else '') for k,v in attrs.items())+'>')
        def handle_startendtag(self,tag,attrs):
            if self.svg_depth or tag=='svg':
                self.out.append(self.get_starttag_text())
            else:self.handle_starttag(tag,attrs)
        def handle_endtag(self,tag):
            if self.svg_depth:
                original_name=self.svg_names.pop()
                assert original_name.lower()==tag
                self.out.append('</'+original_name+'>')
                if tag=='svg':self.svg_depth-=1
                return
            self.out.append('</'+tag+'>')
            if tag=='script':self.script=None
        def handle_data(self,value):
            if self.script=='application/ld+json':
                def walk(v):
                    if isinstance(v,dict):return {k:walk(x) for k,x in v.items()}
                    if isinstance(v,list):return [walk(x) for x in v]
                    return translate(v) if isinstance(v,str) else v
                value=json.dumps(walk(json.loads(value)),ensure_ascii=False).replace('</',r'<\/')
            elif not self.script:value=html.escape(translate(html.unescape(value)),quote=False)
            self.out.append(value)
        def handle_entityref(self,name):self.out.append('&'+name+';')
        def handle_charref(self,name):self.out.append('&#'+name+';')

    public_pages=[p for p in dist.rglob('*.html') if 'en' not in p.relative_to(dist).parts and 'review' not in p.relative_to(dist).parts]
    for path in public_pages:
        rel=path.relative_to(dist)
        source=path.read_text()
        parser=EnglishHTML();parser.feed(source)
        english=''.join(parser.out)
        route='/' if rel.as_posix()=='index.html' else '/'+rel.as_posix().removesuffix('index.html')
        if rel.name=='404.html':route='/404.html'
        alternate='<link rel="alternate" hreflang="ar" href="'+base+route+'"><link rel="alternate" hreflang="en" href="'+base+'/en'+route+'"><link rel="alternate" hreflang="x-default" href="'+base+route+'">'
        def enhance(doc,lang):
            other=('/en'+route) if lang=='ar' else route
            label='English' if lang=='ar' else 'العربية'
            langcode='en' if lang=='ar' else 'ar'
            switch='<a class="language-switch" data-language-switch href="'+other+'" lang="'+langcode+'" dir="'+('ltr' if lang=='ar' else 'rtl')+'" hreflang="'+langcode+'" aria-label="'+('Switch to English' if lang=='ar' else 'التبديل إلى العربية')+'"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a17 17 0 0 1 0 18 17 17 0 0 1 0-18Z"/></svg><span>'+label+'</span></a>'
            doc=doc.replace('<div class="nav-tools">','<div class="nav-tools">'+switch)
            if rel.name!='404.html':doc=doc.replace('</head>',alternate+'</head>')
            doc=doc.replace('</head>','<link rel="stylesheet" href="/bilingual.css"><script src="/language.js" defer></script></head>')
            # A visitor may already have the Arabic-only JavaScript cached.
            for asset in ('app.js','catalog.js','movement.js','language.js','bilingual.css'):
                doc=doc.replace('"/'+asset+'"','"/'+asset+'?v=20261215-en3"')
            if lang=='en':
                doc=doc.replace('Watch the video</span>','Watch the video · Arabic audio</span>')
                doc=re.sub(r'<link rel="preload"[^>]+as="font"[^>]*>','',doc)
            return doc
        path.write_text(enhance(source,'ar'))
        target=dist/'en'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(enhance(english,'en'))

    data=json.loads((dist/'catalog-data.json').read_text())
    for item in data['items']:
        product=products[item['id']]
        item['searchAliases']=' '.join((original[item['id']]['title'],product['title']))
    (dist/'catalog-data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    english=json.loads(json.dumps(data))
    for group in english['groups']:
        group['name']=translate(group['name']);group['href']=local_url(group['href'])
    for item in english['items']:
        item.update(title=products[item['id']]['title'],description=products[item['id']]['description'],group=translate(item['group']),href=local_url(item['href']),contact=whatsapp(item['contact']))
    (dist/'en/catalog-data.json').write_text(json.dumps(english,ensure_ascii=False,separators=(',',':')))
    assert not missing,'Missing English translations:\n'+json.dumps(sorted(missing),ensure_ascii=False,indent=2)
    sitemap=(dist/'sitemap.xml').read_text()
    entries=re.findall(r'<url><loc>(.*?)</loc></url>',sitemap)
    rendered=[]
    for ar in entries:
        en=base+'/en'+ar.removeprefix(base)
        alts='<xhtml:link rel="alternate" hreflang="ar" href="'+ar+'"/><xhtml:link rel="alternate" hreflang="en" href="'+en+'"/>'
        rendered.extend('<url><loc>'+url+'</loc>'+alts+'</url>' for url in (ar,en))
    (dist/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(rendered)+'</urlset>')
    mirror=''.join(mirrored_css((dist/name).read_text()) for name in ('styles.css','experience.css','refinements.css','catalog-hub.css'))
    (dist/'bilingual.css').write_text(mirror+'\n'+(root/'src/bilingual.css').read_text())
    (dist/'language.js').write_text((root/'src/language.js').read_text())
    print(json.dumps({'languages':['ar','en'],'translated_pages':len(public_pages),'translated_image_references':len(products)}))
