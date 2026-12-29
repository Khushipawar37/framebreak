"""Mux masters and build web assets: film, preview loop, poster, colour bars, films.json."""
import json, os, subprocess, sys, concurrent.futures as cf
import numpy as np, cv2
from engine import FF, WORK, W, H, render_shot, reader24
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../docs/films')
def ff(*a): subprocess.run([FF, '-v', 'error', '-y', *map(str, a)], check=True)
ART = 'Artemis II launch '
FILMS = [  # id, title, line, title-card style, loop start, poster time, [(credit, NASA image library id)]
 dict(id='liftoff', title='Liftoff', line='The first crew bound for the Moon in half a century. A quiet sunset, one held breath, then everything at once.', type='font-weight:800;font-stretch:62%', loop=20.5, poster=24.0),
 dict(id='star', title='Star', line='Five years of watching the Sun from orbit, cut like a thriller. The small black dot is a whole planet.', type='font-weight:200;font-stretch:88%;letter-spacing:.04em', loop=20.2, poster=22.0),
 dict(id='heat', title='Heat', line='Rocket engines with the colour taken away, so all that is left is light, metal and pressure.', type='font-weight:900;font-stretch:125%', loop=13.3, poster=14.5),
 dict(id='freefall', title='Freefall', line='Coming home from the Moon, seen through the capsule window. The roar is what the camera recorded on the way down.', type='font-weight:300;font-stretch:125%', loop=17.0, poster=20.5),
 dict(id='needle', title='Needle', line='A supersonic jet that is nearly all nose. Out of the hangar, into the sky, and back down beside its own shadow.', type='font-weight:800;font-stretch:125%', loop=17.2, poster=18.6),
 dict(id='overview', title='Overview', line='Nothing explodes. Eight slow passes over the only place anyone has ever lived.', type='font-weight:200;font-stretch:100%;letter-spacing:.02em', loop=9.0, poster=22.0),
]
def one(f):
    n = f['id']; m = f'{OUT}/{n}.mp4'
    ff('-i', f'{WORK}/{n}_v.mp4', '-i', f'{WORK}/{n}.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', m)
    ff('-ss', f['loop'], '-t', 7, '-i', f'{WORK}/{n}_v.mp4', '-an', '-vf', 'scale=1280:-2,hqdn3d=3:2:4:4', '-c:v', 'libx264', '-crf', 27, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/{n}-loop.mp4')
    ff('-ss', f['poster'], '-i', f'{WORK}/{n}_v.mp4', '-frames:v', 1, '-update', 1, '-q:v', 3, f'{OUT}/{n}.jpg')
    raw = subprocess.run([FF, '-v', 'error', '-i', f'{WORK}/{n}_v.mp4', '-vf', 'scale=48:20:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 960, 3).astype(float)/255; sec = len(a)/24
    w = a.max(2, keepdims=True)+.05; c = (a*w).sum(1)/w.sum(1)  # weight towards what the eye is drawn to
    c = np.array([p.mean(0) for p in np.array_split(c, 420)]); g = c.mean(1, keepdims=True); c = np.clip(g+(c-g)*1.35, 0, 1)**.85
    return {**{k: f[k] for k in ('id', 'title', 'line', 'type')}, 'seconds': round(sec, 2), 'bars': [('%02x%02x%02x' % tuple(int(v*255) for v in q)) for q in c], 'sources': SOURCES[n]}
SOURCES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources.json')))

def grade_pair():
    import engine
    from films.liftoff import shots
    s = {**shots[11], 'frames': 40, 'speed': 1.0, 'shake': 0, 'in': 25, 'from': (.5, .52, .62), 'to': (.5, .52, .62)}
    real = engine.grade
    for tag, fn in (('after', real), ('before', lambda i, *a: i)):
        engine.grade = fn; render_shot(('pair'+tag, 0, s))
        im = [f for f in reader24(f'{WORK}/shots/pair{tag}_00.mp4')][20].astype(float)
        if tag == 'after': im = np.clip(im*1.07, 0, 255)
        cv2.imwrite(f'{OUT}/grade-{tag}.jpg', im.astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    engine.grade = real

if __name__ == '__main__':
    want = sys.argv[1:]; todo = [f for f in FILMS if (not want or f['id'] in want) and os.path.exists(f'{WORK}/{f["id"]}_v.mp4')]
    p = f'{OUT}/films.json'; old = {f['id']: f for f in json.load(open(p))} if os.path.exists(p) else {}
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, todo): old[r['id']] = r; print(r['id'], r['seconds'], f"{os.path.getsize(f'{OUT}/{r['id']}.mp4')/1e6:.0f} MB")
    json.dump([old[f['id']] for f in FILMS if f['id'] in old], open(p, 'w'), separators=(',', ':'))
    if not os.path.exists(f'{OUT}/grade-after.jpg'): grade_pair()
