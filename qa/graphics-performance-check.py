"""Catch foreign-content corruption, excess card-image weight and render blockers."""
from pathlib import Path
import json,re,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];dist=ROOT/'dist'
count=0
for english in (dist/'en').rglob('*.html'):
    arabic=dist/english.relative_to(dist/'en')
    a=re.findall(r'<svg\b.*?</svg>',arabic.read_text(),re.S)
    b=re.findall(r'<svg\b.*?</svg>',english.read_text(),re.S)
    assert a==b,('Arabic and English vector graphics must match exactly',english)
    for svg in b:ET.fromstring(svg)
    assert len(re.findall(r'<link rel="stylesheet"',english.read_text()))==1,english
    assert not re.search(r'rel="preload"[^>]+as="font"',english.read_text()),english
    count+=len(b)
data=json.loads((dist/'en/catalog-data.json').read_text())
for item in data['items']:
    assert item['thumb'] and item['src']
    thumb=dist/item['thumb'].lstrip('/');original=dist/item['src'].lstrip('/')
    assert thumb.exists() and original.exists()
    assert thumb.stat().st_size<=original.stat().st_size
budget=json.loads((ROOT/'qa/performance-budget.json').read_text())
assert budget['thumbnail_image_bytes']<budget['original_image_bytes']*.5,budget
assert budget['movement_js_bytes']<5000 and budget['catalog_js_bytes']<40000,budget
print(json.dumps({'status':'passed','identical_vector_graphics':count,'card_images':len(data['items']),**budget}))
