#!/usr/bin/env python3
"""Render a part: 16:9 split screen (book page LEFT, live whiteboard RIGHT) driven by the VO timing.
Loads <project-dir>/scenes.py (the choreography) into scripts/pyqwb.py and renders frames. Raster only.

Usage: python3 scripts/render.py <project-dir> <command> [args]
  times                       print each scene's start/end and first caption words (to write scenes.py against)
  stills t1 t2 ...            PNG stills at those seconds -> <prj>/shots/tNNNN.NN.png   (storyboard / QA)
  frames F0 F1 out.mp4        render frames [F0, F1) to one silent clip
  batch Q_FIRST Q_LAST        render every scene from question Q_FIRST through Q_LAST -> chunks/batch_<a>-<b>.mp4
                              (review a batch of ~14 questions before rendering the next; 'intro'/'outro' allowed)
  all [--chunk 300] [--jobs 4]   render the whole part in chunks (parallel processes) -> video_only.mp4
  events                      write sfx_events.json (marker scratch, dabs, swishes, whooshes) for make_sfx.py
  plan                        write animation_plan.json for video-director-skill's anim_plan.py / finish.py gates
"""
import os, sys, json, math, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def load(prj):
    import pyqwb as K
    K.setup(prj)
    sp = os.path.join(K.PRJ, 'scenes.py')
    if not os.path.exists(sp): sys.exit(f'{sp} missing (copy template/scenes.py and fill one block per question)')
    exec(compile(open(sp, encoding='utf-8').read(), sp, 'exec'), vars(K))
    K.build_hands()
    return K


def encode_range(K, f0, f1, out):
    K.encode((K.frame(i / K.FPS) for i in range(f0, f1)), out, K.W, K.H, K.FPS); print('wrote', out, f0, f1)


def concat(parts, out):
    lst = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False)
    for p in parts: lst.write(f"file '{os.path.abspath(p)}'\n")
    lst.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst.name, '-c', 'copy', out], check=True)
    print('->', out)


def main():
    A = sys.argv[1:]
    if len(A) < 2 or A[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    prj, cmd = A[0], A[1]
    if cmd == 'all':
        chunk = int(A[A.index('--chunk') + 1]) if '--chunk' in A else 300
        jobs = int(A[A.index('--jobs') + 1]) if '--jobs' in A else 4
        T = json.load(open(os.path.join(prj, 'timing.json'))); n = T['frames']
        os.makedirs(os.path.join(prj, 'chunks'), exist_ok=True)
        rngs = [(a, min(n, a + chunk)) for a in range(0, n, chunk)]
        outs = [os.path.join(prj, 'chunks', f'c{a:05d}.mp4') for a, _ in rngs]
        todo = [(a, b, o) for (a, b), o in zip(rngs, outs) if not os.path.exists(o)]
        procs = []
        for a, b, o in todo:
            procs.append(subprocess.Popen([sys.executable, __file__, prj, 'frames', str(a), str(b), o]))
            if len(procs) >= jobs: procs.pop(0).wait()
        for p in procs: p.wait()
        missing = [o for o in outs if not os.path.exists(o)]
        if missing: sys.exit(f'chunks failed: {missing}')
        concat(outs, os.path.join(prj, 'video_only.mp4')); return
    K = load(prj)
    if cmd == 'frames':
        encode_range(K, int(A[2]), int(A[3]), A[4])
    elif cmd == 'batch':
        a, b = A[2], A[3]
        ids = [str(s.get('q')) for s in K.P['scenes']]
        if a not in ids or b not in ids: sys.exit(f'q ids are {sorted(set(ids))}')
        i0 = ids.index(a); i1 = len(ids) - 1 - ids[::-1].index(b)
        os.makedirs(os.path.join(K.PRJ, 'chunks'), exist_ok=True)
        encode_range(K, int(K.st(i0) * K.FPS), min(K.T['frames'], math.ceil(K.en(i1) * K.FPS)),
                     os.path.join(K.PRJ, 'chunks', f'batch_{a}-{b}.mp4'))
    elif cmd == 'stills':
        from PIL import Image
        os.makedirs(os.path.join(K.PRJ, 'shots'), exist_ok=True)
        for ts in A[2:]:
            p = os.path.join(K.PRJ, 'shots', f't{float(ts):07.2f}.png'); Image.fromarray(K.frame(float(ts))).save(p); print('still', p)
    elif cmd == 'events':
        json.dump(K.SFX, open(os.path.join(K.PRJ, 'sfx_events.json'), 'w')); print(len(K.SFX), 'events')
    elif cmd == 'plan':
        json.dump(K.animation_plan(), open(os.path.join(K.PRJ, 'animation_plan.json'), 'w'), indent=1); print('animation_plan.json')
    elif cmd == 'times':
        for i in range(len(K.T['scenes'])):
            print(i, K.P['scenes'][i].get('q'), round(K.st(i), 2), round(K.en(i), 2), [w['word'] for w in K._SW[i]][:6])
    else:
        print(__doc__); sys.exit(2)


if __name__ == '__main__':
    main()
