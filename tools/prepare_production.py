"""Export the approved static site for its own domain, ready for file hosting."""

import argparse
import json
import re
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

from prepare_pages import ROOT, export


def prepare(url, htaccess=None):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.path not in ('', '/') or parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise ValueError('Use the HTTPS domain root without credentials, path or query')
    origin = f'https://{parsed.netloc}'
    output = ROOT / '_production'
    export(origin, output)
    for path in output.rglob('*.html'):
        text = path.read_text()
        private = path.relative_to(output).as_posix() in ('review/index.html', '404.html', 'en/404.html')
        text = re.sub(r'(<meta name="robots" content=")[^"]*(">)', lambda match: match[1] + ('noindex,nofollow' if private else 'index,follow') + match[2], text)
        path.write_text(text)
    (output / 'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /review/\n\nSitemap: ' + origin + '/sitemap.xml\n')
    if htaccess is not None:
        (output / '.htaccess').write_bytes(htaccess.read_bytes())
    # Only the deployable static output is included; never include source or credentials.
    archive = ROOT / 'RT-Website-Production.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(output.rglob('*')):
            if path.is_file():
                bundle.write(path, path.relative_to(output).as_posix())
    print(json.dumps({'origin': origin, 'output': str(output), 'archive': str(archive), 'bytes': archive.stat().st_size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--htaccess', type=Path, help='Optional server configuration reviewed for this hosting account')
    args = parser.parse_args()
    prepare(args.url, args.htaccess)
