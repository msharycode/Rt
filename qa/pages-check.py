"""Check the exported Pages site, including links from nested product pages."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1] / '_site'
SITE = 'https://msharycode.github.io/Rt/'
PREFIX = '/Rt/'
# The maker's portfolio is a separate website on the same Pages hostname.
EXTERNAL_LINKS = {'https://msharycode.github.io/'}


def check_url(value, current):
    if not value or value.startswith(('#', 'data:', 'mailto:', 'tel:')):
        return
    if value in EXTERNAL_LINKS:
        return
    target = urlsplit(urljoin(current, value))
    if target.netloc != urlsplit(SITE).netloc:
        return
    assert target.path.startswith(PREFIX), (current, value)
    local = ROOT / target.path[len(PREFIX):]
    if target.path.endswith('/'):
        local /= 'index.html'
    assert local.is_file(), (current, value, str(local))


class Page(HTMLParser):
    def __init__(self, current):
        super().__init__()
        self.current = current
        self.base = None
        self.links = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta' and attrs.get('name') == 'site-base-path':
            self.base = attrs.get('content')
        for key in ['href', 'src', 'action', 'poster', 'data-src', 'data-poster', 'data-video']:
            if key in attrs:
                check_url(attrs[key], self.current)
                self.links += 1
        if 'srcset' in attrs:
            for candidate in attrs['srcset'].split(','):
                check_url(candidate.strip().split()[0], self.current)


pages = list(ROOT.rglob('*.html'))
links = 0
for path in pages:
    current = SITE + path.relative_to(ROOT).as_posix()
    parser = Page(current)
    parser.feed(path.read_text())
    assert parser.base == '/Rt', path
    assert 'rt-sparepart-preview.ydhmshary.chatgpt.site' not in path.read_text(), path
    links += parser.links

data = json.loads((ROOT / 'catalog-data.json').read_text())
assert len(data['items']) == 219
for item in data['items']:
    check_url(item['src'], SITE + 'products/')
    check_url(item['href'], SITE + 'products/')
    assert item['contact'].startswith('https://api.whatsapp.com/send?')
for group in data['groups']:
    check_url(group['href'], SITE + 'products/')
    check_url(group['image']['src'], SITE + 'products/')
for path in ROOT.glob('*.css'):
    for match in re.finditer(r'''url\(["']?(/[^)'"\s]+)''', path.read_text()):
        check_url(match[1], SITE + path.name)
assert (ROOT / '.nojekyll').is_file()
assert (ROOT / 'assets/company-film-v6.mp4').stat().st_size == 6505690
assert len(pages) == 75
assert len(list((ROOT / 'en').rglob('*.html'))) == 37
print(json.dumps({'status': 'passed', 'pages': len(pages), 'links': links, 'catalog_images': len(data['items'])}))

