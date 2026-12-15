"""Ship one small stylesheet and sized card images; retain full-size zoom images."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
styles=['styles.css','experience.css','refinements.css','catalog-hub.css','bilingual.css']
css='\n'.join((DIST/name).read_text() for name in styles)
result=subprocess.run([str(ROOT/'node_modules/.bin/esbuild'),'--loader=css','--minify'],input=css,text=True,capture_output=True,check=True)
(DIST/'site.css').write_text(result.stdout)
thumbs={};original_bytes=0;thumb_bytes=0
folder=DIST/'assets/thumbs';folder.mkdir(parents=True,exist_ok=True)
for source in sorted((DIST/'assets/parts').glob('*.webp')):
    signature=hashlib.sha256(source.read_bytes()).hexdigest()[:10]
    target=folder/(source.stem+'-'+signature+'.webp')
    with Image.open(source) as image:
        image.thumbnail((480,480),Image.Resampling.LANCZOS)
        image.save(target,'WEBP',quality=82,method=4)
    if target.stat().st_size>=source.stat().st_size:
        thumbs['/'+source.relative_to(DIST).as_posix()]='/'+source.relative_to(DIST).as_posix()
        thumb_bytes+=source.stat().st_size
    else:
        thumbs['/'+source.relative_to(DIST).as_posix()]='/'+target.relative_to(DIST).as_posix()
        thumb_bytes+=target.stat().st_size
    original_bytes+=source.stat().st_size

for page in DIST.rglob('*.html'):
    if 'review' in page.relative_to(DIST).parts:continue
    text=page.read_text()
    for name in styles:
        text=re.sub(r'<link rel="stylesheet" href="/'+re.escape(name)+r'(?:\?[^\"]*)?">','',text)
    text=text.replace('</head>','<link rel="stylesheet" href="/site.css?v=20261215-en3"></head>')
    def thumbnail_img(match):
        return re.sub(r'(?<![-\w])src="([^"]+)"',lambda src:'src="'+thumbs.get(src[1],src[1])+'"',match[0])
    text=re.sub(r'<img\b[^>]*>',thumbnail_img,text)
    page.write_text(text)

for path in (DIST/'catalog-data.json',DIST/'en/catalog-data.json'):
    data=json.loads(path.read_text())
    for item in data['items']:item['thumb']=thumbs[item['src']]
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))

report={'card_images':len(thumbs),'original_image_bytes':original_bytes,'thumbnail_image_bytes':thumb_bytes,
        'stylesheets_before':len(styles),'stylesheets_after':1,'css_before':len(css.encode()),'css_after':len(result.stdout.encode()),
        'catalog_js_bytes':(DIST/'catalog.js').stat().st_size,'movement_js_bytes':(DIST/'movement.js').stat().st_size}
(ROOT/'qa/performance-budget.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
