"""Turn a picture into a dot screen (halftone) as an inline SVG.

Works with Pillow if it is installed, otherwise with `sips` (built into macOS).

    python3 halftone.py <image> <out.svg> [--cols 60] [--crop x,y,w,h]
        [--gamma 1.4] [--try 0.8,1.4,2.2] [--rmin 0.85] [--rmax 4.7] [--invert]
        [--fill 0.6] [--mark 20] [--id dots] [--title "What the picture shows"]

Start with --try: it writes <out>.try.html with one version per gamma, side by
side, to pick by eye. Rough guide: a print on a dark ground (mezzotint) 0.8 to
1.2; a light line engraving 1.0 to 1.4; a dark etching 2.4 to 3.0; a photo 1.2
to 1.8. Crop tight on the subject: a face reads at about 60 columns, not 25.

Every dot is a <circle> inside <g id="<id>">, with a class you style in CSS:
  .on   dots of the filled part (or every dot without --fill)
  .off  dots not filled yet (only with --fill: top-down fill with a ragged edge,
        exactly round(fill x dots) dots filled)
  .mark a few filled dots right at the edge, to highlight (with --mark N)
The script prints the fill edge as a percentage of the height, to place a line
or a label on it. The SVG has an xmlns, so it also works in an <img>.
"""
import argparse, html, math, os, random, struct, subprocess, sys, tempfile
from shutil import which

ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('out')
ap.add_argument('--cols', type=int, default=60)
ap.add_argument('--crop', help='x,y,w,h in pixels of the source image')
ap.add_argument('--gamma', type=float, default=1.4, help='higher = lighter mid-tones, fewer big dots')
ap.add_argument('--try', dest='tries', help='comma-separated gammas to compare in <out>.try.html')
ap.add_argument('--rmin', type=float, default=0.85); ap.add_argument('--rmax', type=float, default=4.7)
ap.add_argument('--invert', action='store_true', help='big dots on light areas (for light-on-dark pages)')
ap.add_argument('--fill', type=float, help='0..1: fill exactly this share of dots, from the top down')
ap.add_argument('--mark', type=int, default=0, help='number of filled dots to mark at the edge')
ap.add_argument('--id', default='dots', help='id of the <g>; use a different one for each copy on a page')
ap.add_argument('--title', default='Picture as a dot screen')
ap.add_argument('--seed', type=int, default=7)
a = ap.parse_args()

def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout

def load_grey(path, cols):
    """Return (w, h, rows of luminance 0..1) at cols x rows, keeping the aspect ratio."""
    try:
        from PIL import Image
        im = Image.open(path).convert('L')
        if a.crop:
            x, y, w, h = map(int, a.crop.split(',')); im = im.crop((x, y, x + w, y + h))
        rows = max(1, round(cols * im.height / im.width))
        im = im.resize((cols, rows))
        px = list(im.getdata())
        return cols, rows, [[px[r * cols + c] / 255 for c in range(cols)] for r in range(rows)]
    except ImportError:
        pass
    if not which('sips'):
        sys.exit('Needs Pillow (pip install pillow) or macOS sips.')
    src = path
    if a.crop:
        x, y, w, h = map(int, a.crop.split(','))
        src = tempfile.mktemp(suffix='.jpg')
        run(['sips', '-s', 'format', 'jpeg', '-c', str(h), str(w), '--cropOffset', str(y), str(x), path, '--out', src])
    size = run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', src]).split()
    sw, sh = int(size[size.index('pixelWidth:') + 1]), int(size[size.index('pixelHeight:') + 1])
    rows = max(1, round(cols * sh / sw))
    bmp = tempfile.mktemp(suffix='.bmp')
    run(['sips', '-s', 'format', 'bmp', '-z', str(rows), str(cols), src, '--out', bmp])
    b = open(bmp, 'rb').read(); os.remove(bmp)
    if src != path: os.remove(src)
    off = struct.unpack_from('<I', b, 10)[0]; w, h = struct.unpack_from('<ii', b, 18); bpp = struct.unpack_from('<H', b, 28)[0] // 8
    stride = (w * bpp + 3) & ~3; H = abs(h); out = []
    for y in range(H):
        row = off + (H - 1 - y if h > 0 else y) * stride
        out.append([(0.2126 * b[row + x * bpp + 2] + 0.7152 * b[row + x * bpp + 1] + 0.0722 * b[row + x * bpp]) / 255 for x in range(w)])
    return w, H, out

w, h, lum = load_grey(a.image, a.cols)
N = w * h
lo = min(min(r) for r in lum); hi = max(max(r) for r in lum)
span = (hi - lo) or 1
s = 10
rnd = random.Random(a.seed)
on = set(range(N)); marks = set(); edge_pct = None
if a.fill is not None:
    edge = [a.fill * h + 1.6 * math.sin(x / 3.1) + rnd.uniform(-1.2, 1.2) for x in range(w)]
    on = {y * w + x for y in range(h) for x in range(w) if y < edge[x]}
    target = round(a.fill * N)
    depth = lambda k: (k // w) - edge[k % w]          # how far below the edge a dot sits
    if len(on) > target:
        for k in sorted(on, key=depth, reverse=True)[:len(on) - target]: on.discard(k)
    elif len(on) < target:
        on |= set(sorted(set(range(N)) - on, key=depth)[:target - len(on)])
    first_off = [min([y for y in range(h) if y * w + x not in on] or [h]) for x in range(w)]
    edge_pct = sum(first_off) / w / h * 100
    near = sorted(k for k in on if depth(k) >= -4)
    marks = set(rnd.sample(near, min(a.mark, len(near))))

def svg(gamma, gid):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" class="halftone" viewBox="0 0 {w*s} {h*s}" role="img" aria-labelledby="{gid}-t"><title id="{gid}-t">{html.escape(a.title)}</title><g id="{gid}">']
    for y in range(h):
        for x in range(w):
            k = y * w + x
            d = (lum[y][x] - lo) / span
            d = d if a.invert else 1 - d
            r = a.rmin + (a.rmax - a.rmin) * (d ** gamma)
            cls = 'mark' if k in marks else ('on' if k in on else 'off')
            parts.append(f'<circle cx="{x*s+5}" cy="{y*s+5}" r="{r:.1f}" class="{cls}"/>')
    parts.append('</g></svg>')
    return ''.join(parts)

if a.tries:
    gammas = [float(g) for g in a.tries.split(',')]
    cells = ''.join(f'<figure><figcaption>gamma {g}</figcaption>{svg(g, "try" + str(i))}</figure>' for i, g in enumerate(gammas))
    page = ('<!doctype html><meta charset="utf-8"><title>halftone tries</title><style>body{margin:16px;background:#f3efe7;font:13px system-ui;display:grid;'
            f'grid-template-columns:repeat({len(gammas)},1fr);gap:16px}}svg{{width:100%;height:auto}}.on{{fill:#16140f}}.off{{fill:#d6cfc2}}.mark{{fill:#c0392b}}</style>{cells}')
    tp = os.path.splitext(a.out)[0] + '.try.html'
    open(tp, 'w').write(page)
    print(f'{w}x{h} = {N} dots; compare gammas {", ".join(map(str, gammas))} in {os.path.abspath(tp)}')
    sys.exit(0)

open(a.out, 'w').write(svg(a.gamma, a.id))
print(f'{w}x{h} = {N} dots, {os.path.getsize(a.out)//1024} KB' + (f', filled exactly {len(on)} dots ({len(on)/N:.1%}), edge at {edge_pct:.2f}% of the height' if a.fill is not None else ''))
