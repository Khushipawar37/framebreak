"""framebreak edit engine: speed ramps, camera moves, film grade, titles, conform.

A film is a module in studio/films with a FILM dict. Shots are rendered in
parallel to near-lossless intermediates, then conformed with titles and grain.
"""
import subprocess, os, sys, importlib, concurrent.futures as cf
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 804, 24
WORK = os.environ.get('FB_WORK', '/tmp/framebreak')
FF = os.path.join(WORK, 'ffmpeg')
FONT = os.path.join(WORK, 'Archivo.ttf')
cv2.setNumThreads(2)

LOOKS = {  # shadows tint, highlights tint, saturation, contrast, exposure, halation
    'dusk':  dict(sh=(-.012, .004, .030), hi=(.035, .010, -.030), sat=1.05, con=1.16, exp=1.00, hal=.40),
    'fire':  dict(sh=(-.010, .006, .022), hi=(.040, .012, -.035), sat=1.08, con=1.22, exp=.96, hal=.55),
    'cold':  dict(sh=(-.020, .004, .030), hi=(.012, .006, .000), sat=.86, con=1.20, exp=.96, hal=.22),
    'orbit': dict(sh=(-.012, .000, .022), hi=(.016, .008, -.006), sat=1.06, con=1.20, exp=.98, hal=.18),
    'steel': dict(sh=(-.012, .004, .018), hi=(.025, .010, -.015), sat=.72, con=1.28, exp=.98, hal=.42),
    'haze':  dict(sh=(-.020, .002, .030), hi=(.030, .012, -.020), sat=1.45, con=1.30, exp=1.12, hal=.35, blk=.27),
    'star':  dict(sh=(-.004, .000, .010), hi=(.020, .016, .000), sat=.84, con=1.26, exp=1.00, hal=.50),
    'air':   dict(sh=(-.030, .004, .040), hi=(.055, .018, -.040), sat=1.12, con=1.48, exp=1.06, hal=.30),
    'mono':  dict(sh=(0, 0, 0), hi=(0, 0, 0), sat=0, con=1.30, exp=1.0, hal=.25),
}

def reader(path, start, w, h):
    """Yield RGB frames at the native source rate."""
    cmd = [FF, '-v', 'error', '-ss', f'{start:.4f}', '-i', path, '-vf',
           f'scale={w}:{h}:flags=bicubic', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=w*h*3)
    try:
        while True:
            b = p.stdout.read(w*h*3)
            if len(b) < w*h*3: return
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally:
        p.kill(); p.stdout.close(); p.wait()

def probe(path):
    import re
    e = subprocess.run([FF, '-hide_banner', '-i', path], capture_output=True, text=True).stderr
    m = re.search(r'Video:.*?(\d{3,5})x(\d{3,5}).*?([\d.]+) fps', e)
    return int(m[1]), int(m[2]), float(m[3])

def ease(x): return x*x*(3-2*x)

def ramp(speed, n):
    """speed: a number, or [(t0..1, speed), ...] keyframes, smoothly eased."""
    x = np.linspace(0, 1, n)
    if not isinstance(speed, (list, tuple)): return np.full(n, float(speed))
    out = np.empty(n)
    for i, v in enumerate(x):
        for (a, sa), (b, sb) in zip(speed, speed[1:]):
            if v <= b or b == speed[-1][0]:
                out[i] = sa+(sb-sa)*ease(np.clip((v-a)/max(b-a, 1e-6), 0, 1)); break
    return out

def flow_mix(a, b, t, cache):
    """Motion-compensated in-between, so slow motion stays fluid."""
    if t < .04: return a
    if t > .96: return b
    h, w = a.shape[:2]; s = 640/w
    if cache.get('k') is None or cache['k'][0] is not a or cache['k'][1] is not b:
        ga, gb = [cv2.cvtColor(cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for i in (a, b)]
        d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        cache['k'] = (a, b)
        cache['f'] = [cv2.resize(d.calc(p, q, None), (w, h))/s for p, q in ((ga, gb), (gb, ga))]
    f, g = cache['f']; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = np.float32(t)
    A = cv2.remap(a, xx-f[..., 0]*t, yy-f[..., 1]*t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(b, xx-g[..., 0]*(1-t), yy-g[..., 1]*(1-t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(A, float(1-t), B, float(t), 0)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1-.30*np.clip((((xx-W/2)/(W/2))**2*.75+((yy-H/2)/(H/2))**2*.45), 0, 1)**1.5
VIG = VIG[..., None]; del yy, xx

def grade(img, look, exposure=1.0):
    L = LOOKS[look]; x = img.astype(np.float32)/255
    x *= L['exp']*exposure
    if L.get('blk'): x = np.clip(x-L['blk'], 0, None)/(1-L['blk'])
    y = x @ np.array([.2126, .7152, .0722], np.float32)
    # halation: red-orange bloom around bright sources, as on film stock
    q = cv2.resize(np.clip(y-.72, 0, 1), (W//4, H//4), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(q, (0, 0), 5)*.6+cv2.GaussianBlur(q, (0, 0), 26)*.8
    glow = cv2.resize(glow, (W, H))[..., None]
    x = x+glow*np.array([1, .42, .16], np.float32)*L['hal'] if L['sat'] else x+glow*L['hal']*.5
    y = y[..., None]; x = y+(x-y)*L['sat']
    m = np.clip(y, 0, 1)
    x += np.array(L['sh'], np.float32)*(1-m)**2+np.array(L['hi'], np.float32)*m
    x = np.clip(x, 0, None); c = L['con']; p = .40
    x = np.where(x < p, p*(x/p)**c, x)
    x = np.where(x > .70, .70+.30*(1-np.exp(-(x-.70)/.30)), x)  # filmic shoulder
    return np.clip(x*VIG*255, 0, 255).astype(np.uint8)

def enc(path, crf, preset='veryfast', extra=()):
    return subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '3', '-crf', str(crf), '-preset', preset, '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *extra, path], stdin=subprocess.PIPE)

def render_shot(a):
    film, i, s = a; out = f'{WORK}/shots/{film}_{i:02d}.mp4'
    src = f'{WORK}/mezz/{s["src"]}.mp4'; n = s['frames']+s.get('tail', 0)
    sw, sh, sf = probe(src)
    # crop box in source fractions: (centre x, centre y, width); aspect follows W:H
    c0 = s.get('from', (.5, .5, 1.0)); c1 = s.get('to', c0)
    dw = min(sw, 2880); dh = int(round(sh*dw/sw/2))*2; dw = dw//2*2
    sp = ramp(s.get('speed', 1), n); t = np.concatenate([[0], np.cumsum(sp[:-1])])*sf/FPS
    rng = np.random.default_rng(i+7); jit = rng.normal(0, 1, (n+40, 2))
    k = np.hanning(9); k /= k.sum()
    jit = np.stack([np.convolve(jit[:, j], k, 'same') for j in (0, 1)], 1)[20:20+n]*s.get('shake', 0)
    g = reader(src, s['in'], dw, dh); a = next(g); b = next(g, a); idx = 0; cache = {}
    e = enc(out, 12)
    for f in range(n):
        while idx < int(t[f]):
            nb = next(g, None)
            if nb is None: raise SystemExit(f'{film} shot {i} ({s["src"]}) ran out of source at frame {f}/{n}')
            a, b = b, nb; idx += 1
        fr = float(t[f]-int(t[f]))
        img = flow_mix(a, b, fr, cache) if (sp[f]*sf/FPS < 1.6 and fr) else a
        z = f/max(n-1, 1); z = ease(z) if s.get('ease') else z
        cx, cy, cw = [p+(q-p)*z for p, q in zip(c0, c1)]
        bw = cw*dw; bh = bw*H/W
        if bh > dh: bh = dh; bw = bh*W/H
        x0 = np.clip(cx*dw-bw/2+jit[f, 0]*bw/W, 0, dw-bw); y0 = np.clip(cy*dh-bh/2+jit[f, 1]*bw/W, 0, dh-bh)
        M = np.float32([[bw/W, 0, x0], [0, bh/H, y0]])
        if 'rot' in s:
            r = np.deg2rad(s['rot'][0]+(s['rot'][1]-s['rot'][0])*z); q = bw/W; c, d = np.cos(r)*q, np.sin(r)*q
            M = np.float32([[c, -d, x0+bw/2-c*W/2+d*H/2], [d, c, y0+bh/2-d*W/2-c*H/2]])
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        if s.get('flip'): img = img[:, ::-1]
        img = grade(img, s.get('look', 'dusk'), s.get('exp', 1))
        e.stdin.write(img.tobytes())
    g.close(); e.stdin.close()
    if e.wait(): raise SystemExit('encode failed '+out)
    return i

def font(size, wdth=100, wght=600):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([wght, wdth]); return f

def title_layer(t):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    f = font(t.get('size', 120), t.get('wdth', 100), t.get('wght', 600)); tr = t.get('track', 0)
    ws = [d.textlength(c, font=f) for c in t['text']]; tw = sum(ws)+tr*(len(ws)-1)
    x = {'c': W/2-tw/2, 'l': 96, 'r': W-96-tw}[t.get('align', 'c')]; y = t.get('y', .5)*H
    if 'split' in t:  # (letters before the gap, half gap, gap centre x): the subject stands inside the word
        n, g, px = t['split']; x = px-g-sum(ws[:n])-tr*(n-1)
    for j, (c, w) in enumerate(zip(t['text'], ws)):
        if 'split' in t and j == t['split'][0]: x = px+g
        d.text((x, y), c, font=f, fill=255, anchor='lm'); x += w+tr
    return np.asarray(im, np.float32)/255

def conform(name, F):
    shots = F['shots']; total = sum(s['frames'] for s in shots); starts = np.cumsum([0]+[s['frames'] for s in shots])
    rng = np.random.default_rng(3)
    grain = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)*F.get('grain', 6.0) for _ in range(9)]
    T = [(t, title_layer(t)) for t in F.get('titles', [])]
    op = lambda i: reader24(f'{WORK}/shots/{name}_{i:02d}.mp4')
    e = enc(f'{WORK}/{name}_v.mp4', F.get('crf', 21), 'slow', ('-maxrate', '6M', '-bufsize', '12M', '-tune', 'film')); prev = None; f = 0
    for i, s in enumerate(shots):
        cur = op(i); xf = shots[i-1].get('tail', 0) if i else 0
        for k in range(s['frames']):
            img = next(cur).astype(np.float32)*1.07
            if k < xf: m = ease((k+1)/(xf+1)); img = img*m+next(prev).astype(np.float32)*1.07*(1-m)
            if s.get('flash') and k < 5: img += 255*s['flash']*(1-k/5)**2*np.array([1, 1, 1] if s.get('look') == 'mono' else [1, .93, .82], np.float32)
            if s.get('fadein') and k < s['fadein']: img *= ease(k/s['fadein'])
            left = s['frames']-k
            if s.get('fadeout') and left <= s['fadeout']: img *= ease((left-1)/s['fadeout'])
            for t, lay in T:
                q = f-t['at']
                if 0 <= q < t['len']:
                    al = min(1, (q+1)/t.get('in', 1), (t['len']-q)/t.get('out', 1)); zz = 1+t.get('drift', 0)*q/t['len']
                    l = lay if zz == 1 else cv2.warpAffine(lay, np.float32([[zz, 0, W/2*(1-zz)], [0, zz, H/2*(1-zz)]]), (W, H), flags=cv2.INTER_CUBIC)
                    if t.get('behind'):  # matte the title behind whatever stands out from the sky
                        bg = np.median(img[::16, ::16].reshape(-1, 3), 0); ds = np.sqrt(((img-bg)**2).sum(2))
                        ds = cv2.GaussianBlur(cv2.dilate(ds, np.ones((3, 3))), (0, 0), 1.6)
                        l = l*(1-ease(np.clip((ds-95)/60, 0, 1)))
                    l = (l*ease(al))[..., None]; img = img*(1-l)+np.array(t.get('color', (244, 240, 232)), np.float32)*l
            y = img.mean(2)/255; g = grain[rng.integers(9)]
            g = np.roll(g, (int(rng.integers(H)), int(rng.integers(W))), (0, 1))
            img += (g*(.35+.65*np.clip(1-np.abs(y-.35)*1.4, 0, 1))*(y > .004))[..., None]
            e.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes()); f += 1
        prev = cur
    e.stdin.close(); assert e.wait() == 0; assert f == total
    return total

def reader24(p):
    q = subprocess.Popen([FF, '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=W*H*3)
    while True:
        b = q.stdout.read(W*H*3)
        if len(b) < W*H*3: q.wait(); return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def main(name, only=None):
    sys.path.insert(0, os.path.dirname(__file__)); F = importlib.import_module('films.'+name).FILM
    os.makedirs(f'{WORK}/shots', exist_ok=True)
    jobs = [(name, i, s) for i, s in enumerate(F['shots']) if only is None or i in only]
    stage = os.environ.get('FB_STAGE', 'all')
    if stage != 'conform':
        with cf.ProcessPoolExecutor(int(os.environ.get('FB_JOBS', 6))) as ex:
            for i in ex.map(render_shot, jobs): pass
        print(name, len(jobs), 'shots rendered', flush=True)
    if stage == 'shots': return
    n = conform(name, F); print(name, n/FPS, 'seconds')

if __name__ == '__main__':
    main(sys.argv[1], [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None)  # optional: only re-render these shots
