#!/usr/bin/env python3
"""pyq.json + scenes.json -> project.json (the format video-director-skill's timing / captions / mix / mux / QA
scripts read). Checks that every scene's TTS text (vo) and caption text (cap) have the SAME word count, because the
TTS word timestamps are mapped 1:1 onto the Roman-Hinglish caption words.

Usage: python3 scripts/make_project.py <project-dir>

scenes.json is a list; one entry per VO line (a question is usually 3-6 lines):
  {"q": "02",                       question id this line belongs to ("intro", "01".."42", "40A", "outro")
   "vo":  "Question two. What is ... चारों options ...",   text sent to TTS (Devanagari Hindi + English words)
   "cap": "Question 2. What is ... Chaaron options ...",   Roman Hinglish caption, token-for-token with vo
   "action": "what the book hand and the board hand do on this line",   (required: lint fails empty actions)
   "chapter": "Q2 Bremsstrahlung"}  optional: starts a YouTube chapter here (put it on each question's first line)
No voice id or key is written to project.json: tts_cartesia_ts.py reads them from the environment.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyq_config as C


def build(prj):
    cfg = C.load(prj)
    sp = os.path.join(prj, 'scenes.json')
    if not os.path.exists(sp): sys.exit(f'{sp} missing (see docs/SCRIPT_FORMAT.md)')
    S = json.load(open(sp, encoding='utf-8'))
    bad = []; scenes = []
    tm = cfg['timing']
    for i, s in enumerate(S):
        nv, nc = len(s['vo'].split()), len(s['cap'].split())
        if nv != nc: bad.append(f"scene {i} (q {s.get('q')}): vo {nv} words vs cap {nc} words -> {s['cap'][:70]}")
        if not s.get('action', '').strip(): bad.append(f'scene {i}: empty action')
        sc = {"q": str(s.get('q', '')), "vo": s['vo'], "cap": s['cap'], "action": s['action'],
              "lead": s.get('lead', tm['lead']), "hold": s.get('hold', tm['hold'])}
        if s.get('chapter'): sc['chapter'] = s['chapter']
        scenes.append(sc)
    if bad:
        print('FAIL\n  ' + '\n  '.join(bad)); sys.exit(1)
    if scenes and 'hold' not in S[-1]: scenes[-1]['hold'] = tm['last_hold']
    L = cfg['layout']; col = cfg['colors']
    look = C.merge({
        "set": "split screen: LEFT the real book page cropped to one question on a cream paper card over a warm grey desk; "
               "RIGHT a whiteboard where a photographic marker hand draws live; thin red marker divider",
        "palette": ["#F4F1EA", col['ink'], col['accent2'], col['highlighter'], col['accent']],
        "character": "none on camera; the marker hand is the teacher",
        "type": "hand-lettered board text drawn by the tip; marker display face for Q numbers and the trick line",
        "captions": "karaoke-sweep, Roman Hinglish, bottom of the board half, red sweep on the spoken word",
        "camera": "locked split frame; the book card slides in per question",
        "signature": "solving the real book page: yellow highlighter reads the stem, red marker rings + ticks the right "
                     "option and X-es the traps",
        "title_motion": "marker-sweep", "captions_preset": L['captions']['style'], "step_style": "tape-strip",
        "captions_position": "bottom", "reuse_reason": ""}, cfg.get('look'))
    P = {"title": cfg['title'], "language": cfg['language'], "width": L['width'], "height": L['height'], "fps": L['fps'],
         "aspect": [16, 9], "voice_env": cfg['voice']['voice_id_env'], "tts_model": cfg['voice']['model'],
         "engine": "handdrawn/whiteboard-pro", "recipe": "whiteboard", "music_mood": cfg['music_mood'], "lufs": cfg['lufs'],
         "burn_captions": "captions.ass", "intro_lead": tm['intro_lead'], "outro_tail": tm['outro_tail'],
         "credit": cfg['end_card'], "look": look,
         "theme": {"accent": col['accent'], "accent2": col['accent2'], "background": ["#ECECEC"] * 3},
         "scenes": scenes, "sfx": [{"file": "sfx/bed.wav", "at": 0, "gain": 0.9}]}
    json.dump(P, open(os.path.join(prj, 'project.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    qs = sorted({s['q'] for s in scenes if s['q'] not in ('intro', 'outro', '')})
    print(f"project.json: {len(scenes)} scenes, {len(qs)} questions, {sum(len(s['cap'].split()) for s in scenes)} words")


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit(0)
    build(sys.argv[1])
