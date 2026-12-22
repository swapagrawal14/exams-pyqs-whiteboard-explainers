#!/usr/bin/env python3
"""Cartesia TTS with word timestamps, one clip per scene -> vo/sNN.wav + vo/sNN.words.json.
The TTS words are replaced 1:1 by the scene's Roman-Hinglish caption words (make_project.py guarantees equal counts),
so the burned captions sweep exactly on the spoken word.

Usage: python3 scripts/tts_cartesia_ts.py <project-dir> [--force] [--only 3,4] [--workers 4] [--dry-run]

Environment (never commit these, never print them):
  CARTESIA_API_KEY        your Cartesia API key (required unless --dry-run)
  CARTESIA_VOICE_ID       the voice id (your own clone or a library voice). The NAME of this env var can be changed
                          with pyq.json voice.voice_id_env.
Cached clips are reused unless --force (never re-bill a finished line). A line whose TTS word count differs from the
caption word count is reported as COUNT MISMATCH: fix that line's vo/cap and re-run it with --only N --force.
"""
import argparse, base64, concurrent.futures as cf, json, os, sys, wave
import urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyq_config as C

API = 'https://api.cartesia.ai/tts/sse'
SR = 44100


def synth(body, key, version):
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
        'Cartesia-Version': version, 'X-API-Key': key, 'Content-Type': 'application/json'})
    last = ''
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                pcm, words = b'', []
                for line in r:
                    line = line.decode('utf-8', 'replace').strip()
                    if not line.startswith('data:'): continue
                    ev = json.loads(line[5:])
                    if ev.get('type') == 'error': raise RuntimeError(str(ev)[:200])
                    if ev.get('type') == 'chunk' and ev.get('data'): pcm += base64.b64decode(ev['data'])
                    wt = ev.get('word_timestamps')
                    if wt: words += [dict(word=w, start=a, end=b) for w, a, b in zip(wt['words'], wt['start'], wt['end'])]
                if pcm: return pcm, words
                last = 'empty audio'
        except urllib.error.HTTPError as e:
            last = f'HTTP {e.code}'
            if e.code in (400, 401, 402, 403): break
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
    raise RuntimeError(last)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dir'); ap.add_argument('--force', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--only', default=''); ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args(); d = a.dir
    cfg = C.load(d); P = json.load(open(os.path.join(d, 'project.json'), encoding='utf-8'))
    vid, env = C.voice_id(cfg); key = os.environ.get('CARTESIA_API_KEY')
    only = {int(x) for x in a.only.split(',') if x.strip()}
    os.makedirs(os.path.join(d, 'vo'), exist_ok=True)
    if a.dry_run:
        for i, s in enumerate(P['scenes']):
            if not only or i in only: print(f"s{i:02d} q={s.get('q')} {len(s['cap'].split())} words")
        print(f'voice from ${env}: {"set" if vid else "NOT SET"}; key: {"set" if key else "NOT SET"}'); return
    if not vid: sys.exit(f'Set ${env} to your Cartesia voice id')
    if not key: sys.exit('Set CARTESIA_API_KEY')

    def go(i):
        s = P['scenes'][i]; wav = os.path.join(d, 'vo', f's{i:02d}.wav'); wj = wav[:-4] + '.words.json'
        if os.path.exists(wav) and os.path.exists(wj) and not a.force: return i, 'cached'
        body = {"model_id": cfg['voice']['model'], "transcript": s['vo'], "voice": {"mode": "id", "id": vid},
                "language": cfg['language'], "add_timestamps": True,
                "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": SR}}
        try: pcm, words = synth(body, key, cfg['voice']['api_version'])
        except RuntimeError as e: return i, f'FAIL {e}'
        with wave.open(wav, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
        cap = s['cap'].split()
        if len(words) == len(cap):
            for w, c in zip(words, cap): w['word'] = c
            note = 'mapped'
        else: note = f'COUNT MISMATCH tts {len(words)} vs cap {len(cap)}'
        json.dump(words, open(wj, 'w', encoding='utf-8'), ensure_ascii=False)
        return i, round(len(pcm) / (SR * 2), 2), note

    idx = [i for i in range(len(P['scenes'])) if not only or i in only]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for x in ex.map(go, idx): print(x)


if __name__ == '__main__':
    main()
