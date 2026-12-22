#!/usr/bin/env python3
"""Asset prep for one part. Raster only (PNG); never SVG.

Usage:
  python3 scripts/prep_assets.py key   <raw.png> <out.png> [--tol 26]
        board drawing generated on a near-white background -> RGBA cut-out (border flood fill), cropped to content
  python3 scripts/prep_assets.py marks <red_marks_sheet.png> <img-dir>
        one sheet with 4 red-marker marks in reading order (arrow, ring, tick, X) -> img/arrow.png ring.png tick.png
        xmark.png as pure-red alpha marks (any colour of paper behind them is dropped)
  python3 scripts/prep_assets.py page  <book_crop_raw.png> <out.png>
        your own photo/scan crop of ONE question (stem + options), the answer-key strip or the header strip ->
        levels + slight sharpen; it stays the real photo (never redraw or retype the book)
  python3 scripts/prep_assets.py batch <project-dir>
        runs key on raw/<name>.png for every name in pyq.json "drawings", marks on raw/marks.png (if present) and
        page on every book/*_raw.png -> book/*.png
"""
import json, os, sys
import numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage


def key_bg(src, dst, tol=26):
    a = np.array(Image.open(src).convert('RGBA')); rgb = a[..., :3].astype(np.int16)
    edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]); bg = np.median(edge, 0)
    near = (np.abs(rgb - bg).max(2) < tol)
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(border))
    a[..., 3] = cv2.GaussianBlur(np.where(m, 0, 255).astype(np.uint8), (3, 3), 0)
    im = Image.fromarray(a); im.crop(im.getbbox()).save(dst); print('key', dst, im.size)


def marks(src, outdir, names=('arrow', 'ring', 'tick', 'xmark')):
    os.makedirs(outdir, exist_ok=True)
    a = np.array(Image.open(src).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = np.clip((r - (g + b) / 2 - 40) * 3, 0, 255).astype(np.uint8)
    m = np.zeros(a.shape[:2] + (4,), np.uint8); m[..., 0], m[..., 1], m[..., 2] = 214, 40, 40; m[..., 3] = red
    n, lab, st, _ = cv2.connectedComponentsWithStats((red > 60).astype(np.uint8), 8)
    big = sorted([i for i in range(1, n) if st[i, 4] > 1500], key=lambda i: (st[i, 1] // 250, st[i, 0]))
    if len(big) < len(names): print(f'WARNING: found {len(big)} marks, expected {len(names)}; check the sheet')
    for name, i in zip(names, big):
        x, y, w, h = st[i, :4]; sub = m[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6].copy()
        Image.fromarray(sub).save(os.path.join(outdir, f'{name}.png')); print('mark', name, w, h)


def page(src, dst):
    arr = np.array(Image.open(src).convert('RGB')).astype(np.float32)
    lo, hi = np.percentile(arr, 2), np.percentile(arr, 97)
    arr = np.clip((arr - lo) / max(1, hi - lo) * 255, 0, 255)
    Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2)).save(dst); print('page', dst)


def batch(prj):
    cfg = json.load(open(os.path.join(prj, 'pyq.json'), encoding='utf-8'))
    os.makedirs(os.path.join(prj, 'img'), exist_ok=True)
    for n in cfg.get('drawings', []):
        key_bg(os.path.join(prj, 'raw', f'{n}.png'), os.path.join(prj, 'img', f'{n}.png'))
    ms = os.path.join(prj, 'raw', 'marks.png')
    if os.path.exists(ms): marks(ms, os.path.join(prj, 'img'))
    bd = os.path.join(prj, 'book')
    for f in sorted(os.listdir(bd)) if os.path.isdir(bd) else []:
        if f.endswith('_raw.png'): page(os.path.join(bd, f), os.path.join(bd, f.replace('_raw', '')))


if __name__ == '__main__':
    A = sys.argv[1:]
    if not A or A[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    cmd = A[0]
    if cmd == 'key': key_bg(A[1], A[2], int(A[4]) if len(A) > 4 and A[3] == '--tol' else 26)
    elif cmd == 'marks': marks(A[1], A[2])
    elif cmd == 'page': page(A[1], A[2])
    elif cmd == 'batch': batch(A[1])
    else: print(__doc__); sys.exit(2)
