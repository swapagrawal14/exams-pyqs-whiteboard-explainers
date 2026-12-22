#!/usr/bin/env python3
"""Move the burned captions into the RIGHT (board) half, bottom, so the book page on the left stays clean.
Rewrites the margins of the caption style in captions.ass (made by video-director-skill scripts/captions.py) from
pyq.json layout.captions {style, margin_l, margin_r, margin_v}.
Usage: python3 scripts/fix_captions.py <project-dir>
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyq_config as C


def main(prj):
    c = C.load(prj)['layout']['captions']; p = os.path.join(prj, 'captions.ass'); s = open(p, encoding='utf-8').read()
    # ASS Style line ends: ...,Alignment,MarginL,MarginR,MarginV,Encoding
    pat = rf'^(Style: {re.escape(c["style"])},.*?),(\d+),(\d+),(\d+),(\d+),(\d+)$'
    s2, n = re.subn(pat, rf'\1,2,{c["margin_l"]},{c["margin_r"]},{c["margin_v"]},\6', s, flags=re.M)
    if not n: sys.exit(f'no "Style: {c["style"]}" line in {p}; check layout.captions.style')
    open(p, 'w', encoding='utf-8').write(s2)
    print([l for l in s2.splitlines() if l.startswith('Style:')])


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit(0)
    main(sys.argv[1])
