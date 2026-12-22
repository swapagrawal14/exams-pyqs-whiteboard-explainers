#!/usr/bin/env python3
"""Procedural, royalty-free SFX bed from sfx_events.json (written by `render.py <prj> events`) -> sfx/bed.wav.
  draw / write : marker scratch on the board while the hand draws or letters
  mark         : squeaky red-marker dab (ring, tick, X on the book)
  swipe        : soft highlighter swish on the book page
  whoosh       : a book card slides in (uses video-director-skill motion2d/sfx.py whoosh)
  skid         : tyre-skid (an example character gag; add your own kinds below)
Usage: python3 scripts/make_sfx.py <project-dir>
"""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyq_config as C


def main(prj):
    cfg = C.load(prj); sys.path.insert(0, os.path.join(C.vds_root(cfg), 'motion2d'))
    import sfx as X
    SR = 48000; T = json.load(open(os.path.join(prj, 'timing.json')))['duration']
    ev = json.load(open(os.path.join(prj, 'sfx_events.json')))
    out = np.zeros(int(T * SR) + SR); rng = np.random.default_rng(3)

    def bp(x, lo, hi):
        F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))

    def scratch(d, bright=1.0, g=.07):
        n = int(d * SR); t = np.arange(n) / SR
        noise = bp(rng.standard_normal(n), 1800 * bright, 6500 * bright)
        stroke = .55 + .45 * np.abs(np.sin(2 * np.pi * (3.2 + rng.random()) * t + rng.random() * 6)) ** 1.5
        env = np.minimum(1, np.minimum(t / .03, (d - t) / .05)).clip(0, 1)
        return noise / (np.abs(noise).max() + 1e-9) * stroke * env * g

    def skid(d):
        n = int(d * SR); t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(900 - 500 * t / d) / SR
        tone = np.sin(ph) * .5 + bp(rng.standard_normal(n), 700, 3000) * 4
        env = np.minimum(1, t / .02) * np.exp(-t * 3)
        return tone / (np.abs(tone).max() + 1e-9) * env * .16

    def rs(x): return np.interp(np.arange(int(len(x) * SR / X.SR)) * X.SR / SR, np.arange(len(x)), x)

    def add(x, at):
        i = int(at * SR); out[i:i + len(x)] += x[:max(0, len(out) - i)]

    for kind, a, b in ev:
        d = max(.08, b - a)
        if kind in ('draw', 'write'): add(scratch(d, 1.0 if kind == 'draw' else 1.15), a)
        elif kind == 'mark': add(scratch(d, 1.3, .085), a)
        elif kind == 'swipe': add(scratch(d, .6, .05), a)
        elif kind == 'whoosh': w = rs(X.whoosh()); add(w / (np.abs(w).max() + 1e-9) * .2, a)
        elif kind == 'skid': add(skid(d), a)
    out = np.clip(out, -1, 1)
    os.makedirs(os.path.join(prj, 'sfx'), exist_ok=True)
    st = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(prj, 'sfx', 'bed.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    print('sfx/bed.wav', round(len(out) / SR, 1), 's', len(ev), 'events')


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit(0)
    main(sys.argv[1])
