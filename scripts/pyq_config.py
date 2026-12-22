"""Shared config loader for every script in this repo.

A project ("part") is one folder holding:
  pyq.json      settings for the part: book, paper, counter total, end card, voice env names, layout, look
  scenes.json   the spoken lines: [{"q": "02", "vo": ..., "cap": ..., "action": ..., "chapter": ...}, ...]
  scenes.py     the choreography: what the hands draw / highlight / tick on each line (uses scripts/pyqwb.py)
  book/         your own crops of the book page (stem + options per question, answer-key strip, header strip)
  img/          board drawings and red marks (RGBA PNG, keyed by scripts/prep_assets.py)

Nothing here holds a secret. The Cartesia key and voice id are read from the environment only
(CARTESIA_API_KEY and the env var named in pyq.json voice.voice_id_env, default CARTESIA_VOICE_ID).

The render engine (hand-drawn whiteboard kit, photographic marker hands, captions, mix, QA gates) comes from the
companion repo video-director-skill (https://github.com/swapagrawal14/video-director-skill). Point to a checkout with
env VIDEO_DIRECTOR_SKILL=/path/to/video-director-skill, or pyq.json "video_director_skill", or keep it as a sibling
folder next to this repo (../video-director-skill).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

DEFAULTS = {
    "title": "PYQs solved, Part 1",
    "book": {"header": "Book Vol-X  ·  Subject PYQs"},
    "board_title": "Book PYQs",
    "paper": "Exam 20XX",
    "part": 1,
    "total_questions": 40,
    "end_card": "Your Name",
    "language": "hi",
    "voice": {"provider": "cartesia", "model": "sonic-latest", "voice_id_env": "CARTESIA_VOICE_ID",
              "api_version": "2024-11-13"},
    "layout": {"width": 1920, "height": 1080, "fps": 24, "split_x": 948, "board_x0": 990,
               "desk_rgb": [216, 210, 199], "divider_rgb": [214, 40, 40], "header_xy": [40, 26],
               "counter_xy": [1645, 22],
               "captions": {"style": "karaoke-sweep", "margin_l": 990, "margin_r": 36, "margin_v": 34}},
    "board_style": "whiteboard-pro",
    "hands": {"board": "marker-wheatish", "book": "redmarker-wheatish-sleeve", "board_seed": 11, "book_seed": 5},
    "colors": {"ink": "#1A1A1A", "accent": "#D62828", "accent2": "#1E5AA8", "highlighter": "#FFD84D",
               "trap_tap": "#FF963C", "answer_ok": "#1E823C"},
    "timing": {"intro_lead": 0.3, "lead": 0.35, "hold": 0.4, "last_hold": 0.3, "outro_tail": 2.0},
    "music_mood": "calm",
    "lufs": -14,
    "look": {},
}


def merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load(prj):
    p = os.path.join(prj, 'pyq.json')
    if not os.path.exists(p):
        sys.exit(f'{p} missing. Copy template/pyq.json into the project folder and fill it in.')
    return merge(DEFAULTS, json.load(open(p, encoding='utf-8')))


def hex_rgba(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def vds_root(cfg=None, required=True):
    """Locate the video-director-skill checkout (companion engine)."""
    cands = [os.environ.get('VIDEO_DIRECTOR_SKILL'), (cfg or {}).get('video_director_skill'),
             os.path.join(os.path.dirname(REPO), 'video-director-skill')]
    for c in cands:
        if c and os.path.exists(os.path.join(c, 'handdrawn', 'hd.py')):
            return os.path.abspath(c)
    if required:
        sys.exit('video-director-skill not found. git clone https://github.com/swapagrawal14/video-director-skill '
                 'next to this repo, or set VIDEO_DIRECTOR_SKILL=/path/to/it (see SKILL.md step 0).')
    return None


def voice_id(cfg):
    env = cfg['voice'].get('voice_id_env', 'CARTESIA_VOICE_ID')
    return os.environ.get(env), env
