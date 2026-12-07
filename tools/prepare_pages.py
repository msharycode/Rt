"""Export the built website for a GitHub Pages project URL."""

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PREVIEW_URL = 'https://rt-sparepart-preview.ydhmshary.chatgpt.site'
ATTR = re.compile(r'''(?P<name>\b(?:href|src|srcset|action|poster|data-src|data-poster|data-video|data-fallback))=(?P<quote>["'])(?P<value>.*?)(?P=quote)''')
CSS_URL = re.compile(r'''url\((?P<quote>["']?)(?P<value>/(?!/)[^\s)'"\n]*)(?P=quote)\)''')


def export(url, output):
    origin = urlsplit(url)
    if origin.scheme != 'https' or not origin.netloc or origin.query or origin.fragment:
        raise ValueError('Use a complete HTTPS site URL without a query or fragment')
    base_path = origin.path.rstrip('/')
    site_url = f'{origin.scheme}://{origin.netloc}{base_path}'
    output = Path(output).resolve()
    if output == ROOT or output in (ROOT / 'dist', ROOT / 'src', ROOT / 'content', ROOT / 'tools'):
        raise ValueError('Export to a separate build directory')
    # Never remove an arbitrary existing directory: stale generated files are harmless.
    shutil.copytree(ROOT / 'dist', output, dirs_exist_ok=True)

    def local_url(value):
        return base_path + value if value.startswith('/') and not value.startswith('//') else value

    def json_urls(value):
        if isinstance(value, dict):
            return {key: json_urls(item) for key, item in value.items()}
        if isinstance(value, list):
            return [json_urls(item) for item in value]
        if isinstance(value, str):
            return local_url(value.replace(PREVIEW_URL, site_url))
        return value

    for path in output.rglob('*'):
        if not path.is_file() or path.suffix not in {'.html', '.css', '.json', '.xml', '.txt'}:
            continue
        text = path.read_text().replace(PREVIEW_URL, site_url)
        if path.suffix == '.html':
            def attribute(match):
                value = match['value']
                if match['name'] == 'srcset':
                    value = ', '.join(local_url(part.strip()) for part in value.split(','))
                else:
                    value = local_url(value)
                return f'{match["name"]}={match["quote"]}{value}{match["quote"]}'
            text = ATTR.sub(attribute, text)
            text = text.replace('</head>', f'<meta name="site-base-path" content="{base_path}"></head>')
        elif path.suffix == '.css':
            text = CSS_URL.sub(lambda m: f'url({m["quote"]}{local_url(m["value"])}{m["quote"]})', text)
        elif path.suffix == '.json':
            text = json.dumps(json_urls(json.loads(text)), ensure_ascii=False, separators=(',', ':'))
        path.write_text(text)
    (output / '.nojekyll').touch()
    print(json.dumps({'url': site_url + '/', 'base_path': base_path, 'output': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--output', default=str(ROOT / '_site'))
    args = parser.parse_args()
    export(args.url, args.output)
