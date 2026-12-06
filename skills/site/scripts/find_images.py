"""Find and fetch openly licensed images, without any account.

Sources: Openverse (default) and Wikimedia Commons (--source wikimedia).

    python3 find_images.py search "<words>" [--source openverse|wikimedia] [--n 12]
            [--license cc0,pdm] [--sheet folder]
        Lists results (id, licence, size, title) and writes a contact sheet,
        sheet.html, to open in a browser and pick from.

    python3 find_images.py get <id> [<id> ...] --to <folder> [--width 1400]
            [--credits <site>/credits.md]
        Downloads each image (Openverse ids, or wm:<number> ids from a Wikimedia
        search), converts it to a real JPEG (open libraries often serve WebP
        under a .jpg name), resizes it, retries when the server says "too many
        requests", and adds one line per image to the credits file (default:
        credits.md next to the --to folder), with the path relative to it.

Tips: museum collections often title works in their own language (Dutch for
the Rijksmuseum, French for Paris museums): search in that language too.
Default licences are cc0 and pdm (public domain); with by or by-sa, credits
must show on the page.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

OV = 'https://api.openverse.org/v1/images/'
WM = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'site-skill/1.1 (static site builder; image search)'}

def fetch(url, tries=5):
    wait = 2
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                delay = int(e.headers.get('Retry-After') or wait)
                print(f'  server said {e.code}, retrying in {delay}s', file=sys.stderr)
                time.sleep(delay); wait *= 2; continue
            raise
        except urllib.error.URLError:
            if i < tries - 1: time.sleep(wait); wait *= 2; continue
            raise

def strip(s):
    return re.sub(r'<[^>]+>', '', s or '').strip()

def search_openverse(words, n, lic):
    q = urllib.parse.urlencode({'q': words, 'license': lic, 'page_size': n})
    data = json.loads(fetch(OV + '?' + q))
    out = [{'id': r['id'], 'title': r['title'], 'license': r['license'], 'w': r.get('width'), 'h': r.get('height'),
            'thumb': r.get('thumbnail'), 'full': r.get('url'), 'source': r.get('source')} for r in data.get('results', [])]
    return data.get('result_count', 0), out

def search_wikimedia(words, n):
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': words, 'gsrnamespace': 6,
                                'gsrlimit': n, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 400})
    data = json.loads(fetch(WM + '?' + q))
    pages = sorted(data.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
    out = []
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]; meta = ii.get('extmetadata', {})
        out.append({'id': f'wm:{p["pageid"]}', 'title': p['title'].removeprefix('File:'), 'license': strip(meta.get('LicenseShortName', {}).get('value')) or '?',
                    'w': ii.get('width'), 'h': ii.get('height'), 'thumb': ii.get('thumburl'), 'full': ii.get('url'), 'source': 'wikimedia'})
    return len(out), out

def search(args):
    total, res = search_wikimedia(args.words, args.n) if args.source == 'wikimedia' else search_openverse(args.words, args.n, args.license)
    print(f'{total} results for "{args.words}" on {args.source}; showing {len(res)}')
    for r in res:
        print(f'  {r["id"]}  {r["license"][:10]:10} {r["w"]}x{r["h"]}  {r["title"][:60]}  [{r["source"]}]')
    os.makedirs(args.sheet, exist_ok=True)
    cells = ''.join(f'<figure><img src="{html.escape(r["thumb"] or r["full"] or "")}" data-full="{html.escape(r["full"] or "")}" loading="lazy" '
                    f'onerror="if(this.dataset.full&&this.src!==this.dataset.full)this.src=this.dataset.full"><figcaption><b>{r["id"]}</b><br>'
                    f'{html.escape(r["title"][:70])}<br>{html.escape(r["license"])} · {r["w"]}x{r["h"]}</figcaption></figure>' for r in res)
    page = (f'<!doctype html><meta charset="utf-8"><title>{html.escape(args.words)}</title><style>body{{font:12px system-ui;margin:16px;display:grid;'
            f'grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}}img{{width:100%;height:220px;object-fit:contain;background:#eee}}figure{{margin:0}}</style>{cells}')
    path = os.path.join(args.sheet, 'sheet.html')
    open(path, 'w').write(page)
    json.dump(res, open(os.path.join(args.sheet, 'results.json'), 'w'), indent=1)
    print('Contact sheet:', os.path.abspath(path))

def details(i):
    if i.startswith('wm:'):
        q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'pageids': i[3:], 'prop': 'imageinfo', 'iiprop': 'url|extmetadata'})
        p = next(iter(json.loads(fetch(WM + '?' + q))['query']['pages'].values()))
        ii = p['imageinfo'][0]; meta = ii.get('extmetadata', {})
        return {'title': p['title'].removeprefix('File:'), 'creator': strip(meta.get('Artist', {}).get('value')) or 'unknown',
                'page': ii.get('descriptionurl'), 'license': strip(meta.get('LicenseShortName', {}).get('value')) or 'see source page', 'url': ii['url']}
    r = json.loads(fetch(OV + i + '/'))
    return {'title': r['title'], 'creator': r.get('creator') or 'unknown', 'page': r.get('foreign_landing_url'),
            'license': (r['license'] + ' ' + (r.get('license_version') or '')).strip().upper(), 'url': r['url']}

def to_jpeg(src, dst, width):
    try:
        from PIL import Image
        im = Image.open(src).convert('RGB')
        if im.width > width: im = im.resize((width, round(im.height * width / im.width)))
        im.save(dst, 'JPEG', quality=78, optimize=True); return
    except ImportError:
        pass
    if shutil.which('sips'):
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', '--resampleWidth', str(width), src, '--out', dst], check=True, capture_output=True); return
    shutil.copy(src, dst)
    print('  warning: no Pillow and no sips, file copied as is: check its real format with `file`', file=sys.stderr)

def get(args):
    os.makedirs(args.to, exist_ok=True)
    credits = os.path.abspath(args.credits or os.path.join(os.path.dirname(os.path.abspath(args.to)), 'credits.md'))
    lines, failed = [], []
    for i in args.ids:
        raw = None
        try:
            d = details(i)
            slug = re.sub(r'-+', '-', ''.join(ch if ch.isalnum() else '-' for ch in d['title'].lower()))[:40].strip('-') or re.sub(r'\W', '', i)[:8]
            raw = os.path.join(args.to, '.' + slug + '.download')
            open(raw, 'wb').write(fetch(d['url']))
            dst = os.path.join(args.to, slug + '.jpg')
            to_jpeg(raw, dst, args.width)
            rel = os.path.relpath(dst, os.path.dirname(credits))
            lines.append(f'| {rel} | {d["title"]} | {d["creator"]} | {d["page"]} | {d["license"]} |\n')
            print(f'  {dst}  ({os.path.getsize(dst)//1024} KB, {d["license"]})')
        except Exception as e:
            failed.append(i); print(f'  failed: {i}: {e}', file=sys.stderr)
        finally:
            if raw and os.path.exists(raw): os.remove(raw)
        time.sleep(1)
    if lines:
        new = not os.path.exists(credits)
        with open(credits, 'a') as c:
            if new: c.write('# Credits\n\n| File | Work | Author | Source page | Licence |\n|---|---|---|---|---|\n')
            c.writelines(lines)
        print('Credits added to', credits)
    if failed:
        print('Not downloaded (run get again for these):', ' '.join(failed)); sys.exit(1)

ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest='cmd', required=True)
s = sub.add_parser('search'); s.add_argument('words'); s.add_argument('--n', type=int, default=12)
s.add_argument('--source', choices=['openverse', 'wikimedia'], default='openverse')
s.add_argument('--license', default='cc0,pdm', help='Openverse only'); s.add_argument('--sheet', default='_images')
g = sub.add_parser('get'); g.add_argument('ids', nargs='+'); g.add_argument('--to', required=True)
g.add_argument('--width', type=int, default=1400); g.add_argument('--credits')
args = ap.parse_args()
search(args) if args.cmd == 'search' else get(args)
