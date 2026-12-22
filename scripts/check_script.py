#!/usr/bin/env python3
"""Content gate for a part, run BEFORE any TTS money is spent (and again before the full render).
Usage: python3 scripts/check_script.py <project-dir> [--sample]

FAILS (exit 1) when:
  - vo / cap word counts differ on any line (captions would drift off the voice)
  - a line has no "action" (nothing happens on screen while it is spoken)
  - a question's lines never say "Question N" / "Q N" first (the reading of the stem is missing)
  - a question never states the answer ("answer" / "Answer" + option letter) or has no "Trick" line
  - a question marked "doubtful": true in scenes.json never says "book" (book key) or never gives the textbook line
    ("textbook" / a named author such as White & Pharoah)
  - any line or pyq.json credits a tool or AI ("made with", "AI", "ChatGPT", "Claude", "Cartesia", "generated")
  - pyq.json end_card is empty or still "Your Name"
  - not --sample and the question count differs from pyq.json total_questions
WARNS when a question's caption text is over ~140 words (long for a ~30-45 s slot) or under 25 words.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyq_config as C

BANNED = re.compile(r'\b(made with|AI|A\.I\.|ChatGPT|GPT|Claude|Gemini|Cartesia|generated|text[- ]to[- ]speech)\b')


def main(prj, sample=False):
    cfg = C.load(prj); S = json.load(open(os.path.join(prj, 'scenes.json'), encoding='utf-8'))
    E, Wn = [], []
    if not cfg.get('end_card') or cfg['end_card'].strip() in ('', 'Your Name'): E.append('pyq.json end_card not set')
    for k in ('end_card', 'title'):
        if BANNED.search(str(cfg.get(k, ''))): E.append(f'pyq.json {k} credits a tool/AI: {cfg[k]!r}')
    Q = {}
    for i, s in enumerate(S):
        if len(s['vo'].split()) != len(s['cap'].split()): E.append(f'scene {i}: vo/cap word counts differ')
        if not s.get('action', '').strip(): E.append(f'scene {i}: no action')
        if BANNED.search(s['cap']) or BANNED.search(s.get('action', '')):
            E.append(f'scene {i}: mentions a tool/AI ({BANNED.search(s["cap"] + " " + s.get("action", "")).group(0)!r})')
        q = str(s.get('q', ''))
        if q not in ('intro', 'outro', ''): Q.setdefault(q, []).append(s)
    for q, lines in Q.items():
        cap = ' '.join(l['cap'] for l in lines); first = lines[0]['cap']
        num = q.lstrip('0') or '0'
        if not re.match(rf'^(Question|Q)\s*0*{re.escape(num)}\b', first, re.I):
            E.append(f'Q{q}: first line must read the question out ("Question {num}. <stem>")')
        if not re.search(r'\banswer\b', cap, re.I): E.append(f'Q{q}: the answer is never said ("Answer B" / "To answer B")')
        if not re.search(r'\btrick\b', cap, re.I): E.append(f'Q{q}: no spoken "Trick" line')
        if any(l.get('doubtful') for l in lines):
            if not re.search(r'\bbook\b', cap, re.I): E.append(f'Q{q}: doubtful key but the book key is never stated')
            if not re.search(r'textbook|White|Pharoah|Whaites|Neville|Shafer|Bailey|Robbins|Guyton', cap, re.I):
                E.append(f'Q{q}: doubtful key but no textbook line')
        n = len(cap.split())
        if n > 140: Wn.append(f'Q{q}: {n} words (long; ~2.4 words/s means ~{n / 2.4:.0f} s)')
        if n < 25: Wn.append(f'Q{q}: only {n} words (too thin to explain the traps?)')
    if not sample and len(Q) != cfg['total_questions']:
        E.append(f"{len(Q)} questions in scenes.json but pyq.json total_questions = {cfg['total_questions']} (use --sample for a sample)")
    for w in Wn: print('WARN ', w)
    for e in E: print('FAIL ', e)
    print(('SCRIPT CHECK FAILED' if E else 'SCRIPT CHECK PASSED') + f' ({len(Q)} questions, {len(S)} lines, {len(E)} errors, {len(Wn)} warnings)')
    return 1 if E else 0


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not A or '-h' in sys.argv or '--help' in sys.argv: print(__doc__); sys.exit(0)
    sys.exit(main(A[0], '--sample' in sys.argv))
