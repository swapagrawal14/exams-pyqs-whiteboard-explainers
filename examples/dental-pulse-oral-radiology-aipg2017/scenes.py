"""Choreography for the Part 1 SAMPLE (intro + Q2 Bremsstrahlung + Q3 position-distance rule), exactly as rendered
for the approved sample. Executed by scripts/render.py inside scripts/pyqwb.py, so every helper (Card, swipe, mark,
label, pic, stroke, wt, st, en, counter, end_card, ...) and the layout constants (BX0, SPLIT, W, H, RED, BLUE, YEL,
INK) are already in scope.

Scene indexes (project.json order): 0 intro | 1-5 Q2 | 6-9 Q3.  Book-crop coordinates (card.P / swipe / mark) are
pixels measured on the raw crops in book/ (not committed: they are photos of the book).
Board drawings used: img/tube, atom, electron_brake, head_top, operator (+ red marks ring, tick, xmark).
"""
# ================================================================ S0 INTRO
sh = (st(0), en(0))
hdr = Card('hdr', 40, 120, 860, st(0) + .05, sh)
page = Card('p458', 245, 278, 460, st(0) + .6, sh)
label(CFG['board_title'], BX0 + 445, 110, st(0) + .3, sh, size=96, role='title', center=True, dur=1.1)
label('Oral Radiology', BX0 + 445, 225, wt(0, 'Oral') - .1, sh, size=64, color=BLUE, center=True, dur=.9)
pic('tube', BX0 + 60, 360, wt(0, 'Radiology', end=True) - .45, wt(0, 'AIPG') - .05, sh, scale=.62)
beam = stroke([(BX0 + 60 + .62 * 1087 + 5, 360 + .62 * 230), (1880, 360 + .62 * 230 + 4)], wt(0, 'AIPG') - .05, .35, sh, color=RED, width=9, dash=18, arrow=True)
beam.live = marching(beam)
label(CFG['paper'], BX0 + 200, 700, wt(0, 'AIPG') + .3, sh, size=80, role='caption', color=RED, dur=.9)
label(f"{CFG['total_questions']} questions · A to Z", BX0 + 200, 805, wt(0, '42'), sh, size=56, dur=1.1)
ax, ay = hdr.P(320, 62)
mark('ring', ax + 8, ay, 280, 100, wt(0, '2017'), .5, sh)
# "book khol ke, ek ek karke": highlighter runs down the page's first questions, ticks Q1-Q3
QY = [.094, .184, .34]                                   # ticks beside Q1-Q3 stems on the page thumbnail (fraction of card height)
QH = [.143, .234, .381]                                   # highlighter under each stem
for k, y0 in enumerate(QH):
    yy_ = page.y + y0 * page.rgba.shape[0] - 40
    SWIPES.append(dict(x=page.x + page.pad + 40, y=yy_, w=170, h=20, t0=wt(0, 'book') + .3 * k, t1=wt(0, 'book') + .3 * k + .3, show=sh, col=YEL + (130,), seed=40 + k))
    HSEG.append(('R', wt(0, 'book') + .3 * k, wt(0, 'book') + .3 * k + .3, lambda t, k=k, yy_=yy_: (page.x + page.pad + 40 + 170 * min(1, max(0, (t - wt(0, 'book') - .3 * k) / .3)), yy_ + 11)))
for k, wd in enumerate(['ek', 'karke', 'solve']):
    mark('tick', page.x + 8, page.y + QY[k] * page.rgba.shape[0], 44, 36, wt(0, wd) + (.1 if k == 0 else 0), .25, sh)
lt = label('trap kyun galat', BX0 + 200, 885, wt(0, 'Trap'), sh, size=50, dur=.8)
mark('xmark', lt.x + lt.D.rgba.shape[1] + 40, 912, 56, 48, wt(0, 'galat') + .4, .3, sh, hand='B')
mark('tick', 1820, 800, 100, 80, wt(0, 'Chalo'), .35, sh, hand='B')

# ================================================================ Q2 (scenes 1-5)
q2 = (st(1), en(5))
counter('02', q2)
c2 = Card('q2', 40, 240, 860, st(1) + .05, q2)
k2 = Card('key', 40, 940, 760, st(1) + .4, q2)
swipe(c2, 95, 8, 655, 58, wt(1, 'What'), wt(1, 'radiation', end=True), q2)
for k, (lx, ly) in enumerate([(105, 75), (95, 215), (95, 315), (85, 410)]):     # "chaaron options": tap a b c d
    swipe(c2, lx - 15, ly - 20, lx + 45, ly + 22, wt(1, 'Chaaron') + .45 * k, wt(1, 'Chaaron') + .45 * k + .3, q2, color=(255, 150, 60), alpha=110)
label('Q2 · Bremsstrahlung', BX0, 95, st(1) + .5, q2, size=60, role='title', dur=1.0)
AX, AY, AS = 1450, 240, .6                                     # atom 688 -> 413 px
NX, NY = AX + 344 * AS, AY + 344 * AS                          # nucleus centre
atom = pic('atom', AX, AY, wt(1, 'par'), wt(1, 'hai', k=1, end=True) + .2, q2, scale=AS, lf=.6)
atom.live = spin(atom)
lb = label('brems = brake', BX0 + 20, 172, wt(2, 'Bremsstrahlung'), q2, size=46, color=BLUE, dur=.8)
label('strahlung = radiation', BX0 + 20, 228, wt(2, 'German'), q2, size=46, color=BLUE, dur=1.0)
stroke([(BX0 + 175, 225), (BX0 + 290, 222)], wt(2, 'braking'), .35, q2, color=RED, width=6)
gun = pic('tube', BX0 + 5, 290, wt(2, 'Tube'), wt(2, 'speed', end=True), q2, scale=.2)
label('tungsten', AX + 200, AY - 50, wt(2, 'tungsten'), q2, size=38, center=True, dur=.6)
G0 = (BX0 + 5 + 217, 290 + 52)
inbound = [G0, (NX - 175, NY + 30)]
bend = bez((NX - 175, NY + 30), (NX - 30, NY + 150), (NX + 40, NY + 300))
stroke(inbound, wt(2, 'electron'), 1.2, q2, color=BLUE, width=8)
swipe(c2, 470, 250, 745, 292, wt(2, 'target') - .2, wt(2, 'takrata', end=True), q2, color=(255, 150, 60), alpha=100)
for k, ang in enumerate([200, 240, 160]):
    c0 = (NX - 175, NY + 30); v = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    stroke([(c0[0] + 40 * v[0], c0[1] + 40 * v[1]), (c0[0] + 75 * v[0], c0[1] + 75 * v[1])], wt(2, 'takrata') + .18 * k, .18, q2, color=RED, width=5)
label('+ pulls −', 1245, 292, wt(3, 'kheench') - .1, q2, size=40, role='caption', color=RED, dur=.7)
label('+  +', NX - 34, NY - 30, wt(3, 'Nucleus'), q2, size=46, role='caption', color=(255, 255, 255, 255), dur=.5)
pull = stroke(bez((NX - 40, NY + 20), (NX - 100, NY + 10), (NX - 160, NY + 20), 30), wt(3, 'positive'), .6, q2, color=RED, width=6, arrow=True)
label('pull', NX - 150, NY - 40, wt(3, 'charge'), q2, size=36, role='caption', color=RED, dur=.4)
stroke(bend, wt(3, 'mud'), .8, q2, color=BLUE, width=8, arrow=True)
label('slow!', NX + 120, NY + 200, wt(3, 'slow'), q2, size=40, role='caption', color=BLUE, dur=.5)
BP = (NX - 120, NY + 70)
def sq_pts(ph=0.0, n=56): return [(BP[0] - k * 6.0, BP[1] + k * 3.2 + 16 * math.sin(k * .55 - ph)) for k in range(n)]
sqi = stroke(sq_pts(), wt(3, 'X-ray'), .7, q2, color=RED, width=7, arrow=True)
sqi.live = lambda t, D=sqi.D: D._draw(1.0, pts_override=np.array(sq_pts((t - sqi.t1) * 6), np.float32) - (D.ox, D.oy))
label('X-ray photon', BX0 + 70, 560, wt(3, 'photon'), q2, size=42, role='caption', color=RED, dur=.7)
stroke(bend[:40], wt(3, 'speed'), .8, q2, color=RED, width=4)
# electron character acts: shot out of the gun, waits near the nucleus (tugged), swings round the bend, brakes, wobbles
EL = png('electron_brake', .2)
PATH_E = np.array(inbound + bend, np.float32); _d = np.r_[0, np.cumsum(np.hypot(*np.diff(PATH_E, axis=0).T))]
S_IN = np.hypot(*(np.array(inbound[1]) - np.array(inbound[0]))) / _d[-1]
def e_s(t):
    a0, a1 = wt(2, 'electron'), wt(2, 'electron') + 1.2
    if t < a1: return S_IN * ease((t - a0) / 1.2)
    b0, b1 = wt(3, 'mud'), wt(3, 'slow', end=True) + .2
    if t < b0: return S_IN
    u = min(1, (t - b0) / (b1 - b0)); u = 1 - (1 - u) ** 2.4; return S_IN + (1 - S_IN) * u
def e_draw(f, t):
    if not (wt(2, 'electron') <= t < en(5)): return
    s_ = e_s(t); x = np.interp(s_ * _d[-1], _d, PATH_E[:, 0]); y = np.interp(s_ * _d[-1], _d, PATH_E[:, 1]); im = EL.rgba
    if wt(3, 'positive') <= t < wt(3, 'mud'):                               # tugged toward the nucleus
        k = t - wt(3, 'positive'); x += 18 * math.sin(k * 7); y -= 12 * abs(math.sin(k * 5))
    if t >= wt(5, 'Brems'):                                                 # trick beat: slams brakes again, shudders
        k = (t - wt(5, 'Brems')); x += 9 * math.sin(k * 40) * math.exp(-k * 1.2); y += 3 * math.sin(k * 33)
    if t > wt(3, 'slow', end=True) + .2:                                    # idle: breathes / bobs
        k = t - wt(3, 'slow'); y += 4 * math.sin(k * 4.5)
        sq_ = 1 + .06 * math.sin(k * 4.5)
        h_, w_ = im.shape[:2]; im = cv2.resize(im, (int(w_ * sq_), int(h_ / sq_)))
    over(f, im, x - im.shape[1] / 2, y - im.shape[0] * .75, alpha=min(1, (t - wt(2, 'electron')) / .2))
ACTORS.append(e_draw)
SFX.append(('whoosh', wt(2, 'electron'), wt(2, 'electron') + .5)); SFX.append(('skid', wt(3, 'slow'), wt(3, 'slow') + .6)); SFX.append(('skid', wt(5, 'Brems'), wt(5, 'Brems') + .5))
# answer + traps on the book (red hand) and on the board
swipe(c2, 140, 198, 1010, 298, wt(4, 'B', exact=True) + .1, wt(4, 'B', exact=True) + .6, q2, color=RED[:3], alpha=48)
bx, by = c2.P(112, 222)
mark('ring', bx, by, 92, 80, wt(4, 'decelerated') + .2, .4, q2, ang=-4)
tx, ty = c2.P(38, 240)
mark('tick', tx, ty, 80, 64, wt(4, 'decelerated') + .65, .35, q2)
kx, ky = k2.P(245, 52); mark('ring', kx, ky, 120, 62, wt(4, 'braked'), .35, q2)
ax_, ay_ = c2.P(115, 100); mark('xmark', ax_, ay_, 70, 60, wt(4, 'A', exact=True), .35, q2)
cx_, cy_ = c2.P(110, 320); mark('xmark', cx_, cy_, 70, 60, wt(4, 'C', exact=True), .35, q2)
lbk = label('b) braked electrons', BX0, 742, wt(4, 'answer'), q2, size=38, color=(30, 130, 60, 255), dur=.9)
mark('tick', lbk.x + lbk.D.rgba.shape[1] + 30, 762, 46, 38, wt(4, 'decelerated') + .2, .25, q2, hand='B')
la = label('a) shell jump = characteristic', BX0, 792, wt(4, 'shell'), q2, size=38, dur=1.0)
lc = label('c) light se electron = photoelectric', BX0, 842, wt(4, 'light'), q2, size=38, dur=1.1)
mark('xmark', la.x + la.D.rgba.shape[1] + 30, 814, 42, 36, wt(4, 'radiation'), .25, q2, hand='B')
mark('xmark', lc.x + lc.D.rgba.shape[1] + 30, 864, 42, 36, wt(4, 'effect'), .25, q2, hand='B')
label('TRICK:', BX0, 900, wt(5, 'Trick'), q2, size=48, role='caption', dur=.5)
label('BRAKE maaro, X-ray niklo!', BX0 + 190, 900, wt(5, 'BRAKE') - .3, q2, size=50, role='caption', color=RED, dur=1.3)

# ================================================================ Q3 (scenes 6-9)
q3 = (st(6), DUR)
counter('03', q3)
c3 = Card('q3', 40, 150, 860, st(6) + .05, q3)
k3 = Card('key', 40, 940, 760, st(6) + .4, q3)
swipe(c3, 112, 18, 500, 68, wt(6, 'Position'), wt(6, 'rule', end=True), q3)
for k, (b0, b1, b2, b3) in enumerate([(700, 78, 860, 120), (700, 275, 860, 320), (575, 468, 730, 512), (560, 620, 720, 665)]):  # "6 feet" in each
    swipe(c3, b0, b1, b2, b3, wt(6, '6') + .28 * k, wt(6, '6') + .28 * k + .25, q3, color=(120, 200, 255), alpha=110)
for k, (b0, b1, b2, b3) in enumerate([(588, 128, 772, 172), (575, 322, 757, 368), (562, 515, 708, 562), (520, 668, 700, 712)]):
    swipe(c3, b0, b1, b2, b3, wt(6, 'angle') + .25 * k, wt(6, 'angle') + .25 * k + .25, q3, color=(255, 150, 60), alpha=95)
label('Q3 · Position-distance rule', BX0, 95, st(6) + .5, q3, size=58, role='title', dur=1.1)
l6 = label('6 ft = same in all', BX0 + 20, 172, wt(6, 'same') - .4, q3, size=42, color=BLUE, dur=.9)
mark('tick', l6.x + l6.D.rgba.shape[1] + 30, 195, 44, 36, wt(6, 'toh'), .25, q3, hand='B')
label('angle = asli khel!', BX0 + 20, 225, wt(6, 'khel') - .2, q3, size=42, color=RED, dur=.9)
HX, HY = 1440, 590
HS = .30
pic('head_top', HX - 865 * HS / 2, HY - 607 * HS / 2 - 20, wt(7, 'Upar'), wt(7, 'sir', end=True), q3, scale=HS)
TS = .28
pic('tube', HX + 105, HY - 460 * TS / 2 + 10, wt(7, 'tube'), wt(7, 'yahan', end=True) + .3, q3, scale=TS, flip=True)
cr = stroke([(HX + 110, HY + 8), (BX0 + 15, HY + 8)], wt(7, 'Central'), .7, q3, color=RED, width=8, dash=22, arrow=True)
cr.live = marching(cr, 90)
label('central ray', BX0 + 10, HY + 22, wt(7, 'aage'), q3, size=36, color=RED, dur=.6)
R = 280
def ray(th, r=R): return (HX + r * math.cos(math.radians(th)), HY - r * math.sin(math.radians(th)))
def ray_dn(th, r=R): return (HX + r * math.cos(math.radians(th)), HY + r * math.sin(math.radians(th)))
t90 = wt(7, '90'); t135 = wt(7, '135')
wedge_up = [(HX, HY)] + [ray(a) for a in np.linspace(90, 135, 20)]
wedge_dn = [(HX, HY)] + [ray_dn(a) for a in np.linspace(90, 135, 20)]
stroke([ray(90, 100), ray(90)], t90 - .1, .45, q3, width=6)
stroke([ray(135, 100), ray(135)], t135, .45, q3, width=6, fill_poly=wedge_up, fill_rgba=(30, 90, 168, 60))
stroke([ray_dn(90, 100), ray_dn(90)], t135 + .5, .35, q3, width=5)
stroke([ray_dn(135, 100), ray_dn(135)], t135 + .85, .35, q3, width=5, fill_poly=wedge_dn, fill_rgba=(30, 90, 168, 60))
label('90°', ray(90, R + 10)[0] + 8, ray(90, R + 10)[1] - 10, t90 + .3, q3, size=40, role='caption', dur=.4)
label('135°', ray(135, R + 30)[0] - 60, ray(135, R + 30)[1] - 20, t135 + .4, q3, size=40, role='caption', dur=.5)
OP = ray(113, R - 25)
stroke([ray(113, 100), ray(113, R - 95)], wt(7, '6'), .5, q3, color=BLUE, width=6, arrow=True)
label('≥ 6 ft', ray(152, 215)[0] - 60, ray(152, 215)[1] - 30, wt(7, 'feet'), q3, size=44, role='caption', color=BLUE, dur=.5)
OS = .17
opi = pic('operator', OP[0] - 312 * OS / 2, OP[1] - 673 * OS + 25, wt(7, 'Operator'), wt(7, 'Operator') + .9, q3, scale=OS, lf=.6)
def op_live(t, it=opi):   # operator steps into the wedge on "khada", then breathes / sways
    im = it.D.rgba; h_, w_ = im.shape[:2]
    a = 2.0 * math.sin((t - it.t1) * 2.2); hop = 0.0
    if wt(7, 'khada') <= t < wt(7, 'khada') + .6: hop = 22 * math.sin(math.pi * (t - wt(7, 'khada')) / .6)
    M = cv2.getRotationMatrix2D((w_ / 2, h_ - 4), a, 1.0); M[1, 2] -= hop
    out = np.zeros((h_ + 30, w_ + 20, 4), np.float32); M[0, 2] += 10; M[1, 2] += 30
    return cv2.warpAffine(im, M, (w_ + 20, h_ + 30), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
opi.live = op_live; opi.live_off = (-10, -30)
label('?', HX + 230, HY - 330, wt(8, 'Kyun'), q3, size=110, role='caption', color=RED, dur=.45)
for k, th in enumerate([40, 65, -40, -65]):
    p0 = ray(th, 115); p1 = ray(th, 235)
    stroke([p0, p1], wt(8, 'scatter') + .15 * k, .3, q3, color=(120, 120, 120, 255), width=5, arrow=True)
label('scatter', HX + 120, HY - 300, wt(8, 'scatter') + .7, q3, size=36, color=(100, 100, 100, 255), dur=.5)
mark('ring', HX - 10, HY - 15, 250, 210, wt(8, 'patient'), .5, q3, hand='B')
label('head = shield', BX0 + 10, HY + 230, wt(8, 'shield'), q3, size=42, color=BLUE, dur=.8)
swipe(c3, 160, 72, 1048, 252, wt(8, 'Answer') + .1, wt(8, 'Answer') + .6, q3, color=RED[:3], alpha=48)
ox, oy = c3.P(140, 92)
mark('ring', ox, oy, 92, 80, wt(8, 'A', exact=True) - .15, .35, q3, ang=-4)
tx, ty = c3.P(48, 110); mark('tick', tx, ty, 80, 64, wt(8, 'A', exact=True) + .25, .35, q3)
kx, ky = k3.P(412, 66); mark('ring', kx, ky, 120, 62, wt(8, 'A', exact=True) + .65, .35, q3)
label('6 feet ki doori,', 1540, 790, wt(9, '6'), q3, size=44, role='caption', color=RED, dur=.8)
label('90 se 135 zaroori!', 1540, 850, wt(9, '90'), q3, size=44, role='caption', color=RED, dur=.9)
endt = voend(9) + .1
end_card(endt - .9, q3)
