"""Original score and sound design, synthesised from scratch and cut to picture."""
import numpy as np, subprocess, os, re
from scipy.signal import fftconvolve, butter, sosfilt
from engine import FF, WORK
SR = 48000
rng = np.random.default_rng(11)

def hz(m): return 440*2**((m-69)/12)
def tl(d): return np.arange(int(d*SR))/SR
def lp(x, f, o=2): return sosfilt(butter(o, min(f, 23000), 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def adsr(n, a, r):
    e = np.ones(n); a = min(int(a*SR), n); r = min(int(r*SR), n)
    if a: e[:a] = np.sin(np.linspace(0, np.pi/2, a))**2
    if r: e[-r:] *= np.cos(np.linspace(0, np.pi/2, r))**2
    return e
def saw(f, t, ph=0):
    k = np.arange(1, max(2, min(60, int(9000/f))))
    out = np.zeros_like(t)
    for n in k: out += np.sin(2*np.pi*f*n*t+ph*n)/n
    return out*.6

class Mix:
    def __init__(s, dur): s.n = int(dur*SR); s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n)); s.duck = np.ones(s.n)
    def add(s, x, at, gain=1., send=.2, pan=0.):
        x = np.atleast_2d(x)
        if x.shape[0] == 1: x = np.vstack([x*np.sqrt(.5*(1-pan)), x*np.sqrt(.5*(1+pan))])*1.2
        i = int(at*SR); j = 0
        if i < 0: j, i = -i, 0
        m = min(x.shape[1]-j, s.n-i)
        if m <= 0: return
        s.dry[:, i:i+m] += x[:, j:j+m]*gain; s.wet[:, i:i+m] += x[:, j:j+m]*gain*send
    def pump(s, at, depth=.6, rel=.35):
        i = int(at*SR); m = min(int(rel*SR), s.n-i)
        if m > 0: s.duck[i:i+m] = np.minimum(s.duck[i:i+m], 1-depth*(1-np.linspace(0, 1, m))**1.6)
    def out(s, path, music=None, room=3.2, lufs=-14, env=None):
        n = int(room*SR); t = np.arange(n)/SR
        ir = rng.normal(0, 1, (2, n))*np.exp(-t*6.2/room); ir = lp(hp(ir, 160), 5200); ir /= np.sqrt((ir**2).sum(1, keepdims=True))
        x = s.dry+fftconvolve(s.wet, ir, axes=1)[:, :s.n]*1.0
        if music is not None: x += (music.dry+fftconvolve(music.wet, ir, axes=1)[:, :s.n])*s.duck
        x = hp(x, 28); x -= lp(x, 75, 1)*.5  # keep sub for cinemas, leave body for laptops
        mid = lp(hp(x, 320), 3400); x += mid*1.3+np.tanh(lp(x, 130)*2.2/np.percentile(np.abs(x), 99))*np.percentile(np.abs(x), 99)*.22+hp(x, 3200)*1.4
        if env: x *= 10**(np.interp(np.arange(s.n)/SR, *zip(*[(t, g*.35 if g < 0 else g) for t, g in env]))/20)
        x = x/np.percentile(np.abs(x), 99.7)*.72; x = np.tanh(x*1.15)/np.tanh(1.5)
        e = np.ones(s.n); q = int(.35*SR); e[-q:] = np.linspace(1, 0, q)**2; x *= e
        # one fixed gain to the loudness target, then a limiter: the quiet parts stay quiet
        pipe = lambda x, *o: subprocess.run([FF, '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *o], input=(x.T*.8).astype(np.float32).tobytes(), capture_output=True, check=True).stderr.decode()
        i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', pipe(x, '-af', 'ebur128', '-f', 'null', '-'))[-1])
        pipe(x, '-af', f'volume={lufs-i:.2f}dB,alimiter=limit=0.87:attack=3:release=60:level=0', '-ar', str(SR), path)

def pad(notes, dur, bright=900, a=1.2, r=1.6):
    t = tl(dur); L = np.zeros((2, t.size))
    for m in notes:
        for d in (-.09, -.03, .05, .10):
            ph = rng.uniform(0, 6.28); v = saw(hz(m+d), t, ph); p = .5+d*4
            L += np.vstack([v*(1-p), v*p])
    return lp(L, bright)*adsr(t.size, a, r)/len(notes)*.35
def strings(m, dur, bright=2600, a=.08, r=.2):
    t = tl(dur); v = .12*np.sin(2*np.pi*5.2*t)*np.clip(t/.4, 0, 1)
    x = sum(saw(hz(m+d), t+v*.0004, i) for i, d in enumerate((-.06, 0, .07)))
    return lp(x, bright)*adsr(t.size, a, r)*.22
def pulse(m, dur=.16, bright=1400):
    t = tl(dur); return lp(saw(hz(m), t)+.5*saw(hz(m+.08), t), bright)*np.exp(-t*16)*.55
def piano(m, dur=3.5, vel=1):
    t = tl(dur); f = hz(m); x = np.zeros_like(t)
    for n in range(1, 9): x += np.sin(2*np.pi*f*n*np.sqrt(1+.0004*n*n)*t)*np.exp(-t*(1.1+n*.75))/n**1.5
    return lp(x*adsr(t.size, .004, .5), 3200)*.5*vel
def boom(dur=2.6, f0=92, f1=31):
    t = tl(dur); f = f1+(f0-f1)*np.exp(-t*11); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.1)
    return np.tanh(x*2.2)*.8+lp(rng.normal(0, 1, t.size), 900)*np.exp(-t*24)*.7
def taiko(f=74, dur=.9):
    t = tl(dur); x = np.sin(2*np.pi*(f*t+1.9*(1-np.exp(-t*30))))*np.exp(-t*6.5)
    return np.tanh(x*1.8)*.7+hp(lp(rng.normal(0, 1, t.size), 2600), 300)*np.exp(-t*55)*.55
def tick(f=5200, dur=.05):
    t = tl(dur); return (np.sin(2*np.pi*f*t)*.4+hp(rng.normal(0, 1, t.size), 4000)*.5)*np.exp(-t*130)
def braam(m=26, dur=3.2, bright=1500):
    t = tl(dur); x = np.zeros((2, t.size))
    for i, (o, g) in enumerate(((0, 1), (7, .5), (12, .7), (12.08, .5), (-.07, .8))):
        v = saw(hz(m+o), t, i)*g; x += np.vstack([v, np.roll(v, 220+90*i)])
    c = np.exp(-t*1.5)[None]; x = lp(np.tanh(x*.9), bright)*c+lp(x, 260)*(1-c)*.5
    return x*adsr(t.size, .02, 1.2)*.55
def riser(dur, f0=180, f1=5200):
    t = tl(dur); z = t/dur; x = rng.normal(0, 1, (2, t.size)); out = np.zeros_like(x); N = 40; b = np.linspace(0, t.size, N+1).astype(int)
    for i in range(N):
        fc = f0*(f1/f0)**(i/N); s0 = max(0, b[i]-2000); seg = lp(hp(x[:, s0:b[i+1]], fc*.6), fc*1.5); out[:, b[i]:b[i+1]] = seg[:, b[i]-s0:]
    tone = np.sin(2*np.pi*np.cumsum(110*2**(z*2.5))/SR)*.25
    return (out*1.1+tone)*z**2.6*.7
def reverse(x): return np.atleast_2d(x)[:, ::-1]
def whoosh(dur=.7):
    t = tl(dur); z = t/dur; x = rng.normal(0, 1, (2, t.size)); e = np.sin(np.pi*z**1.7)**3
    return lp(hp(x, 260), 2600)*e*.55
def rumble(dur, a=.3, r=2, bright=170):
    n = int(dur*SR); x = np.cumsum(rng.normal(0, 1, (2, n)), 1); x = lp(hp(x, 28), bright); x /= x.std()
    m = 1+.5*np.interp(np.arange(n), np.arange(0, n+2400, 2400), rng.normal(0, 1, n//2400+2)[:len(np.arange(0, n+2400, 2400))])
    return np.tanh(x*.5*m)*adsr(n, a, r)*.6
def crackle(dur, a=.2, r=2, rate=70):
    """Rocket crackle: dense random shock bursts through a dark filter."""
    n = int(dur*SR); x = np.zeros((2, n))
    for _ in range(int(rate*dur)):
        i = rng.integers(0, max(1, n-3000)); k = rng.integers(500, 2600); q = np.arange(k)/SR
        x[:, i:i+k] += rng.normal(0, 1, k)*np.exp(-q*rng.uniform(60, 220))*rng.uniform(.2, 1)**2*rng.uniform(.5, 1, (2, 1))
    return lp(hp(x, 90), 2400)*adsr(n, a, r)*.9
def wind(dur, a=1, r=1):
    n = int(dur*SR); x = lp(hp(rng.normal(0, 1, (2, n)), 220), 800); q = np.arange(0, n+SR//2, SR//2)
    return x*(.5+.5*np.interp(np.arange(n), q, rng.uniform(0, 1, q.size)))*adsr(n, a, r)*.22
def sample(path, start, dur, a=.05, r=.3):
    raw = subprocess.run([FF, '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', f'{WORK}/{path}', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(float); return x*adsr(x.shape[1], a, r)

if __name__ == '__main__':  # python score.py <film>: write the score and mux the master
    import sys, importlib, re
    n = sys.argv[1]; F = importlib.import_module('films.'+n).FILM; F['score'](f'{WORK}/{n}.wav')
    if len(sys.argv) > 2:
        subprocess.run([FF, '-v', 'error', '-y', '-i', f'{WORK}/{n}_v.mp4', '-i', f'{WORK}/{n}.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-shortest', '-movflags', '+faststart', sys.argv[2]], check=True)
