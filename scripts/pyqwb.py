"""pyqwb: the split-screen solve-along toolkit (book page LEFT, live whiteboard RIGHT). Raster only.

scripts/render.py calls setup(<project-dir>) and then executes the project's scenes.py inside this module's
namespace, so scenes.py can call every helper below directly (no imports needed). See docs/LAYOUT.md for the frame
map and examples/*/scenes.py for a full worked choreography.

Timing helpers (all times in seconds on the final timeline, driven by the VO; never hand-type absolute times):
  st(i), en(i)            scene i start / end           vo(i), voend(i)    VO start / end inside scene i
  wt(i, 'word', k=0, end=False, exact=False)   start (or end) of the k-th caption word in scene i starting with 'word'
  qspan('02')             (start, end) of all scenes whose "q" is '02'       qscenes('02') -> their indexes
LEFT (book) helpers, drawn by the RED-marker hand:
  Card(name, x, y, w, t_in, show)   your book crop book/<name>.png on a paper card, slides in at t_in
  card.P(bx, by)                    book-crop pixel -> frame pixel (measure positions on the raw crop)
  swipe(card, x0, y0, x1, y1, t0, t1, show, color=YEL)   highlighter under text as the VO reads it
  trap(card, bx, by, t, show)       red X on a trap option (call on the word that names the trap)
  answer(card, band, ring_xy, tick_xy, t, show, key=None, key_xy=None)   red band + ring + tick (+ ring on key strip)
RIGHT (board) helpers, drawn by the BLACK-marker hand:
  pic(name, x, y, t0, t1, show, scale)     draw-on of img/<name>.png       label(txt, x, y, t0, show, ...)
  stroke(pts, t0, dur, show, color, width, arrow=, dash=)   marker line     mark(name, cx, cy, w, h, t0, dur, show)
  counter(q, show)  'Q 02 / 42' tape strip      end_card(t, show)  end-card name written by the red hand
"""
import os, sys, json, math, re
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pyq_config as C

ITEMS = []; SFX = []; CARDS = []; SWIPES = []; ACTORS = []; TAPES = []; HSEG = []; CAMS = []; DRAWN = []
_cache = {}


def setup(prj):
    """Load config, timing and words, import the hand-drawn kit, build the background. Call once."""
    global PRJ, CFG, P, T, WORDS, W, H, FPS, SPLIT, BX0, IMG, BOOK, DUR, S, BG, _SW
    global INK, RED, BLUE, YEL, TAP, OKG
    PRJ = os.path.abspath(prj); CFG = C.load(PRJ)
    sys.path.insert(0, os.path.join(C.vds_root(CFG), 'handdrawn'))
    import hd
    g = globals()
    for k in dir(hd):                       # bring the kit (DrawOn, HandPath, text_img, font, over, ...) in
        if not k.startswith('_') and k not in g: g[k] = getattr(hd, k)
    P = json.load(open(f'{PRJ}/project.json', encoding='utf-8'))
    T = json.load(open(f'{PRJ}/timing.json')); WORDS = json.load(open(f'{PRJ}/words.json', encoding='utf-8'))
    L = CFG['layout']; W, H, FPS = L['width'], L['height'], L['fps']; SPLIT, BX0 = L['split_x'], L['board_x0']
    IMG, BOOK, DUR = f'{PRJ}/img', f'{PRJ}/book', T['duration']
    col = CFG['colors']
    INK = C.hex_rgba(col['ink']); RED = C.hex_rgba(col['accent']); BLUE = C.hex_rgba(col['accent2'])
    YEL = C.hex_rgba(col['highlighter'])[:3]; TAP = C.hex_rgba(col['trap_tap'])[:3]; OKG = C.hex_rgba(col['answer_ok'])
    S = load_style(CFG['board_style'])
    BG = paper(W, H, S)
    desk = np.zeros((H, SPLIT, 3), np.float32) + np.array(L['desk_rgb'], np.float32)
    rng = np.random.default_rng(4)
    n = cv2.GaussianBlur(rng.normal(0, 1, (H, SPLIT)).astype(np.float32), (0, 0), 1.2) * 4 + \
        cv2.GaussianBlur(rng.normal(0, 1, (H, SPLIT)).astype(np.float32), (0, 0), 30) * 18
    BG[:, :SPLIT] = np.clip(desk + n[..., None], 0, 255).astype(np.uint8)
    yy = np.arange(H); xs = (SPLIT + 3 * np.sin(yy / 57.0) + 1.5 * np.sin(yy / 13.0)).astype(int)
    for y in range(H): BG[y, xs[y] - 3:xs[y] + 4] = tuple(L['divider_rgb'])
    over(BG, text_img(CFG['book']['header'], font(S, 'body', 34), (60, 56, 50, 255)), *L['header_xy'])
    _SW = [[w for w in WORDS if st(i) <= w['start'] < en(i)] for i in range(len(T['scenes']))]


# ---------------------------------------------------------------- timing
def st(i): return T['scenes'][i]['t']
def en(i): return T['scenes'][i]['t'] + T['scenes'][i]['d']
def vo(i): return T['scenes'][i]['t'] + T['scenes'][i]['off']
def voend(i): return vo(i) + T['scenes'][i]['vo']
def qscenes(q): return [i for i, s in enumerate(P['scenes']) if str(s.get('q')) == str(q)]
def qspan(q):
    ix = qscenes(q)
    if not ix: raise KeyError(f'no scenes with q={q!r}')
    return (st(ix[0]), en(ix[-1]))


def wt(i, sub, k=0, end=False, exact=False):
    norm = lambda s: re.sub(r'[^\w-]', '', s).lower()
    hits = [w for w in _SW[i] if (norm(w['word']) == sub.lower() if exact else norm(w['word']).startswith(sub.lower()))]
    if not hits: raise KeyError(f'scene {i}: no word {sub!r} in {[w["word"] for w in _SW[i]]}')
    return hits[min(k, len(hits) - 1)]['end' if end else 'start']


# ---------------------------------------------------------------- drawables
class Stroke:
    """A marker line drawn along a polyline (raster, cv2): grows from the first point, tip = growing end.
    Same interface as DrawOn.pro so the hand follows it."""
    def __init__(self, pts, color, width=7, dash=0, arrow=False, fill_poly=None, fill_rgba=None):
        Pp = np.array(pts, np.float32)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(Pp, axis=0).T))]
        n = max(2, int(d[-1] / 3)); u = np.linspace(0, d[-1], n)
        self.P = np.stack([np.interp(u, d, Pp[:, 0]), np.interp(u, d, Pp[:, 1])], 1)
        pad = 30 + width
        allp = self.P if fill_poly is None else np.vstack([self.P, np.array(fill_poly, np.float32)])
        self.ox, self.oy = allp[:, 0].min() - pad, allp[:, 1].min() - pad
        self.w = int(allp[:, 0].max() - self.ox + pad); self.h = int(allp[:, 1].max() - self.oy + pad)
        self.L = self.P - (self.ox, self.oy); self.color = color; self.width = width; self.dash = dash; self.arrow = arrow
        self.fill_poly = None if fill_poly is None else (np.array(fill_poly, np.float32) - (self.ox, self.oy))
        self.fill_rgba = fill_rgba
        self.rgba = self._draw(1.0)

    def _draw(self, p, phase=0.0, pts_override=None):
        im = np.zeros((self.h, self.w, 4), np.uint8)
        k = max(2, int(len(self.L) * p))
        if self.fill_poly is not None and p >= .999:
            cv2.fillPoly(im, [self.fill_poly.astype(np.int32)], self.fill_rgba, cv2.LINE_AA)
        pts = self.L[:k] if pts_override is None else pts_override
        if self.dash:
            seg = max(2, int(self.dash / 3)); ph = int(phase) % (seg * 2)
            for s0 in range(-seg * 2 + ph, len(pts) - 1, seg * 2):
                if s0 + seg + 1 <= 0: continue
                s0 = max(0, s0)
                cv2.polylines(im, [pts[s0:s0 + seg + 1].astype(np.int32)], False, self.color, self.width, cv2.LINE_AA)
        else:
            cv2.polylines(im, [pts.astype(np.int32)], False, self.color, self.width, cv2.LINE_AA)
        if self.arrow and p >= .999:
            e = self.L[-1]; v = self.L[-1] - self.L[-6]; v = v / (np.linalg.norm(v) + 1e-6); nrm = np.array([-v[1], v[0]])
            a = 26 + self.width
            for s in (1, -1):
                q = e - v * a + nrm * s * a * .55
                cv2.line(im, tuple(e.astype(int)), tuple(q.astype(int)), self.color, self.width, cv2.LINE_AA)
        return im.astype(np.float32)

    def pro(self, p, lf=1.0):
        if p >= 1: return self.rgba, None
        k = max(1, int(len(self.L) * p) - 1)
        return self._draw(p), (float(self.L[k][0]), float(self.L[k][1]))


class It:
    def __init__(self, D, x, y, t0, t1, show, lf=.55, hand='B', post=None, seed=0, move=None, alpha=None, live=None):
        self.D, self.x, self.y, self.t0, self.t1, self.show, self.lf, self.hand = D, x, y, t0, t1, show, lf, hand
        self.post = post; self.seed = seed; self.move = move; self.alpha = alpha; self.live = live

    def prog(self, t): return 1.0 if self.t1 <= self.t0 else min(1, max(0, (t - self.t0) / (self.t1 - self.t0)))
    def off(self, t): return self.move(t) if self.move else (0, 0)

    def tip(self, t):
        if t < self.t0 or t > self.t1: return None
        _, tp = self.D.pro(self.prog(t), self.lf)
        if tp is None: return None
        dx, dy = self.off(t); return (self.x + dx + tp[0], self.y + dy + tp[1])


def png(name, scale=1.0, flip=False):
    k = (name, scale, flip)
    if k not in _cache:
        im = Image.open(f'{IMG}/{name}.png').convert('RGBA')
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        _cache[k] = DrawOn(im, scale=scale, ink='dark')
    return _cache[k]


def pic(name, x, y, t0, t1, show, scale=1.0, lf=.55, flip=False, **kw):
    """Board drawing img/<name>.png drawn on by the hand from t0 to t1."""
    it = It(png(name, scale, flip), x, y, t0, t1, show, lf, **kw); ITEMS.append(it); DRAWN.append((t0, f'img/{name}.png'))
    if t1 > t0: SFX.append(('draw', t0, t1))
    return it


def mark(name, cx, cy, w, h, t0, dur, show, ang=0.0, hand='R', **kw):
    """Red mark img/<name>.png (ring / tick / xmark / arrow) centred on (cx, cy). Book side = red hand ('R')."""
    im = Image.open(f'{IMG}/{name}.png').convert('RGBA').resize((int(w), int(h)), Image.LANCZOS)
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    D = DrawOn(im, ink='alpha'); it = It(D, cx - im.width / 2, cy - im.height / 2, t0, t0 + dur, show, 1.0, hand=hand, **kw)
    ITEMS.append(it); SFX.append(('mark', t0, t0 + dur)); DRAWN.append((t0, f'img/{name}.png')); return it


def label(txt, x, y, t0, show, size=44, color=None, role='body', dur=None, center=False, hand='B', **kw):
    """Hand-lettered text, written left to right by the hand tip."""
    im = text_img(txt, font(S, role, size), color or INK)
    D = DrawOn(Image.fromarray(im.astype(np.uint8)), ink='alpha', order='ltr')
    dur = dur or min(1.6, max(.45, .05 * len(txt)))
    xx = x - im.shape[1] / 2 if center else x
    it = It(D, xx, y, t0, t0 + dur, show, 1.0, hand=hand, **kw); ITEMS.append(it); SFX.append(('write', t0, t0 + dur)); return it


def stroke(pts, t0, dur, show, color=None, width=7, hand='B', **kw):
    D = Stroke(pts, color or INK, width, **kw); it = It(D, D.ox, D.oy, t0, t0 + dur, show, 1.0, hand=hand)
    ITEMS.append(it); SFX.append(('draw', t0, t0 + dur)); return it


def instant(it): it.t1 = it.t0 = it.show[0]; it.hand = None; return it


def marching(it, speed=70):
    """live effect for a dashed stroke: the dashes march (a beam / ray that is 'on')."""
    D = it.D; return lambda t: D._draw(1.0, phase=(t - it.t1) * speed / 3)


def spin(it, rate=7.0):
    """live effect: the finished drawing slowly rotates (atoms, gears)."""
    def f(t):
        im = it.D.rgba; h_, w_ = im.shape[:2]; M = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), -(t - it.t1) * rate, 1.0)
        return cv2.warpAffine(im, M, (w_, h_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return f


def bez(p0, p1, p2, n=60):
    u = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2))
    return ((1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2).tolist()


def back_ease(u):
    c = 1.4; u = min(1, max(0, u)); return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# ---------------------------------------------------------------- book cards (the real page crop)
class Card:
    """A book crop book/<name>.png on a paper card with a soft shadow. Slides in from the left with overshoot."""
    def __init__(self, name, x, y, w, t_in, show):
        im = Image.open(f'{BOOK}/{name}.png').convert('RGB'); s = w / im.width
        im = im.resize((int(w), int(im.height * s)), Image.LANCZOS); self.s = s
        pad = 18; card = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (250, 248, 242, 255)); card.paste(im, (pad, pad))
        sh = np.zeros((card.height + 60, card.width + 60, 4), np.float32); sh[30:-30, 30:-30, 3] = 120
        sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
        self.sh = sh; self.rgba = np.array(card).astype(np.float32); self.pad = pad
        self.x, self.y, self.t_in, self.show = x, y, t_in, show; CARDS.append(self); SFX.append(('whoosh', t_in, t_in + .45))
        DRAWN.append((t_in, f'book/{name}.png'))

    def dx(self, t):
        u = (t - self.t_in) / .55
        if u >= 1: return 0.0
        return -(1 - back_ease(max(0, u))) * (self.x + self.rgba.shape[1] + 40)

    def P(self, bx, by):
        """book-crop pixel (raw crop coords) -> frame coords (settled)."""
        return (self.x + self.pad + bx * self.s, self.y + self.pad + by * self.s)

    def draw(self, f, t):
        if not (self.show[0] <= t < self.show[1]) or t < self.t_in: return
        dx = self.dx(t); over(f, self.sh, self.x + dx - 30 + 8, self.y - 30 + 10); over(f, self.rgba, self.x + dx, self.y)


def swipe(card, bx0, by0, bx1, by1, t0, t1, show, color=None, alpha=110, hand='R'):
    """Highlighter under book text, in book-crop coords; grows with the reading. The red hand pulls it along."""
    x0, y0 = card.P(bx0, by0); x1, y1 = card.P(bx1, by1)
    SWIPES.append(dict(x=x0, y=y0, w=int(x1 - x0), h=int(y1 - y0), t0=t0, t1=t1, show=show, col=(color or YEL) + (alpha,), seed=len(SWIPES)))
    SFX.append(('swipe', t0, t1))
    if hand:
        HSEG.append((hand, t0, t1, lambda t, x0=x0, y0=y0, w=x1 - x0, h=y1 - y0, a=t0, b=t1: (x0 + w * min(1, max(0, (t - a) / max(.05, b - a))), y0 + h * .55)))


def trap(card, bx, by, t, show, size=(70, 60)):
    """Red X on a trap option at book-crop (bx, by). Call it on the VO word that names the trap."""
    x, y = card.P(bx, by); return mark('xmark', x, y, size[0], size[1], t, .35, show)


def answer(card, band, ring_xy, tick_xy, t, show, key=None, key_xy=None):
    """The TICK moment on the book: faint red band over the right option (band = bx0, by0, bx1, by1 in crop px),
    red ring on the option letter, red tick in the margin, and a ring on the answer-key strip entry if given."""
    swipe(card, *band, t + .1, t + .6, show, color=RED[:3], alpha=48)
    rx, ry = card.P(*ring_xy); mark('ring', rx, ry, 92, 80, t + .2, .4, show, ang=-4)
    tx, ty = card.P(*tick_xy); mark('tick', tx, ty, 80, 64, t + .65, .35, show)
    if key is not None and key_xy is not None:
        kx, ky = key.P(*key_xy); mark('ring', kx, ky, 120, 62, t + 1.0, .35, show)


# ---------------------------------------------------------------- camera (optional slow push)
def drift(a, b, z0=1.0, z1=1.02, c=None):
    c = c or (W / 2, H / 2)
    CAMS.append((a, b, lambda t: (c[0], c[1], z0 + (z1 - z0) * ease((t - a) / (b - a)))))


def cam_at(t):
    for a, b, f in CAMS:
        if a <= t < b: return f(t)
    return (W / 2, H / 2, 1.0)


# ---------------------------------------------------------------- Q counter (tape strip) + end card
def over_rgba(dst, src, x, y):
    h, w = src.shape[:2]; a = src[..., 3:4] / 255
    dst[y:y + h, x:x + w, :3] = dst[y:y + h, x:x + w, :3] * (1 - a) + src[..., :3] * a


def tape(txt):
    im = text_img(txt, font(S, 'caption', 40), (40, 36, 30, 255)); h, w = im.shape[:2]
    t = np.zeros((h + 24, w + 48, 4), np.float32); t[..., :3] = (236, 222, 170); t[..., 3] = 225
    t[:, :6, 3] = t[:, -6:, 3] = 120
    over_rgba(t, im, 24, 12)
    return np.array(Image.fromarray(t.astype(np.uint8)).rotate(2.5, resample=Image.BICUBIC, expand=True)).astype(np.float32)


def counter(q, show):
    """'Q 02 / 42' tape strip, top right, for the time window show = (t0, t1)."""
    qq = f'{int(q):02d}' if str(q).isdigit() else str(q)
    TAPES.append((show[0], show[1], tape(f"Q {qq} / {CFG['total_questions']}"), *CFG['layout']['counter_xy']))


def end_card(t, show, x=470, y=868, size=52):
    """The end-card name (pyq.json end_card) written by the red hand under the book. No tool / AI credit ever."""
    return label(CFG['end_card'], x, y, t, show, size=size, role='caption', center=True, hand='R', dur=1.2)


# ---------------------------------------------------------------- frame
def build_hands():
    global PATH_B, PATH_R
    hc = CFG['hands']
    HB = hand_for(S, hand=hc['board'], seed=hc.get('board_seed', 11), frame_h=H)
    HR = hand_for(S, hand=hc['book'], seed=hc.get('book_seed', 5), frame_h=H)
    PATH_B = HandPath(HB, [(it.t0, it.t1, it.tip) for it in ITEMS if it.hand == 'B' and it.t1 > it.t0] + [(a, b, fn) for h, a, b, fn in HSEG if h == 'B'], glide=1.0)
    PATH_R = HandPath(HR, [(it.t0, it.t1, it.tip) for it in ITEMS if it.hand == 'R' and it.t1 > it.t0] + [(a, b, fn) for h, a, b, fn in HSEG if h == 'R'], glide=1.0)


def frame(t):
    f = BG.copy()
    for c in CARDS: c.draw(f, t)
    for s in SWIPES:
        if s['show'][0] <= t < s['show'][1] and t >= s['t0']:
            p = min(1, (t - s['t0']) / max(.05, s['t1'] - s['t0']))
            im = marker_swipe(s['w'], s['h'], s['col'], p, seed=s['seed'])
            x, y = int(s['x']), int(s['y']); h_, w_ = im.shape[:2]          # multiply: highlighter sits under the ink
            reg = f[y:y + h_, x:x + w_].astype(np.float32); a = im[..., 3:4] / 255
            f[y:y + h_, x:x + w_] = np.clip(reg * (1 - a) + reg * (im[..., :3] / 255) * a, 0, 255).astype(np.uint8)
    for (a, b, img, x, y) in TAPES:
        if a <= t < b:
            u = min(1, (t - a) / .35); over(f, img, x, y - (1 - back_ease(u)) * 90)
    for it in ITEMS:
        if not (it.show[0] <= t < it.show[1]) or t < it.t0: continue
        p = it.prog(t); lx, ly = 0, 0
        if p < 1: im, _ = it.D.pro(p, it.lf)
        elif it.live: im = it.live(t); lx, ly = getattr(it, 'live_off', (0, 0))
        else: im = boil(it.D.rgba, t, .7, seed=it.seed + (id(it) % 50))
        dx, dy = it.off(t); over(f, im, it.x + dx + lx, it.y + dy + ly)
    for act in ACTORS: act(f, t)
    PATH_R.draw(f, t); PATH_B.draw(f, t)
    cx, cy, z = cam_at(t)
    if abs(z - 1) > 1e-3:
        M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return f


def animation_plan():
    """animation_plan.json for video-director-skill's anim_plan.py gate: one 'handdrawn' shot per scene, listing the
    drawings and book crops that appear in it (from what scenes.py registered)."""
    shots = []
    for i, sc in enumerate(P['scenes']):
        a, b = st(i), en(i)
        dr = sorted({p for t0, p in DRAWN if a <= t0 < b})
        if not dr:   # a talking-over-the-board line: the visible book card(s) still count as its drawings
            dr = sorted({f'book/{os.path.basename(p)}' for t0, p in DRAWN if p.startswith('book/') and t0 < b})[-1:]
        shots.append({"id": f's{i:02d}', "t": [round(a, 3), round(b, 3)], "method": "handdrawn", "drawings": dr,
                      "objects": ["marker lines, arrows and labels drawn live by the hand on the VO words",
                                  "red-marker hand highlights, rings, ticks and X-es the book page"],
                      "action": sc['action']})
    return {"engine": "handdrawn/whiteboard-pro (DrawOn.pro + Stroke + two photographic hands)", "shots": shots}
