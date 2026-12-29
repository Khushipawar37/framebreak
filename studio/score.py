"""One continuous score for all eight rooms, synthesised from scratch at 120 BPM.

Each room lasts four bars, and every sound effect sits on the frame that causes it.
"""
import os, re, subprocess, sys
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

WORK = os.environ.get('FB_WORK', os.path.expanduser('~/.cache/framebreak')); FF = f'{WORK}/ffmpeg'
SR, BEAT, ROOM = 48000, .5, 8
ORDER = ['pins', 'silk', 'glass', 'fuzz', 'slice', 'stairs', 'puff', 'again']
rng = np.random.default_rng(7)

def hz(m): return 440*2**((m-69)/12)
def tl(d): return np.arange(int(d*SR))/SR
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def nz(t): return rng.normal(0, 1, t.size)
def env(t, a, r): return np.clip(t/a, 0, 1)*np.clip((t[-1]-t)/r, 0, 1)
def glide(f): return np.sin(2*np.pi*np.cumsum(f)/SR)

def kick():
    t = tl(.38); return np.tanh(glide(47+130*np.exp(-t*42))*np.exp(-t*8.5)*1.7)*.8+hp(nz(t), 2500)*np.exp(-t*260)*.12
def clap():
    t = tl(.3); return lp(hp(nz(t), 900), 6500)*(np.exp(-t*26)*.45+sum(np.exp(-np.abs(t-d)*500) for d in (.0, .011, .022))*.4)*.55
def hat(o=0):
    t = tl(.16 if o else .05); return hp(nz(t), 7500)*np.exp(-t*(26 if o else 90))*.22
def bass(m, d):
    t = tl(d); f = hz(m); return np.tanh((np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.18*np.sin(6*np.pi*f*t)*np.exp(-t*14))*1.3)*env(t, .006, .05)*np.exp(-t*1.6)*.5
def keys(ms, d):
    t = tl(d); L = np.zeros((2, t.size))
    for i, m in enumerate(ms):
        f = hz(m); v = np.sin(2*np.pi*f*t+1.3*np.exp(-t*5)*np.sin(2*np.pi*f*t)+.25*np.exp(-t*12)*np.sin(2*np.pi*f*7*t))*np.exp(-t*1.5); p = .3+.4*i/len(ms); L += np.vstack([v*(1-p), v*p])
    return L*env(t, .004, .12)*.30
def marimba(m):
    t = tl(1.1); f = hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*5.5)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*18)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*45))*.55
def bell(m, d=2.6):
    t = tl(d); f = hz(m); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*q)*g for k, q, g in ((1, 1.5, 1), (2.76, 2.8, .45), (5.4, 5, .22), (8.9, 9, .1)))*.28
def harp(m):
    t = tl(1.8); f = hz(m); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2+k*1.3))/k**1.4 for k in range(1, 8))*.36
def thud(f=70):
    t = tl(.4); return np.tanh(glide(f*(1+1.6*np.exp(-t*50)))*np.exp(-t*11)*1.6)*.55
def rush(d, a=300, b=3800, peak=.75):
    """Air: band noise that opens and closes. Used for the dive into and out of the ball."""
    t = tl(d); z = t/d; e = np.where(z < peak, (z/peak)**2.4, ((1-z)/(1-peak))**1.6); x = np.zeros((2, t.size)); n = rng.normal(0, 1, (2, t.size))
    for q, c in enumerate(np.geomspace(a, b, 6)): x += hp(lp(n, c*1.6), c*.6)*np.exp(-((e*5-q)/1.3)**2)
    return x*e*.55
def swish(up=1):
    t = tl(.22); z = t/.22; n = nz(t); return (hp(lp(n, 5200), 2000)*np.exp(-((z-.3)/.16)**2)+hp(n, 5200)*np.exp(-((z-.5)/.14)**2))*.4+np.sin(2*np.pi*3150*t)*np.exp(-np.maximum(t-.05, 0)*30)*(t > .05)*.05
def yip(a, b, d=.2):
    t = tl(d); z = t/d; f = a*(b/a)**(np.sin(z*np.pi/2)); v = glide(f)+.5*glide(2*f)+.3*glide(3*f); return lp(v, 1100+1700*.6)*env(t, .012, .08)*.34
def inflate(m):
    t = tl(.42); z = t/.42; f = hz(m)*(1+.9*z**.6)*(1+.012*np.sin(2*np.pi*31*t)); sq = lp(np.tanh(glide(f)*3), 2600)*.20; return (sq+hp(lp(nz(t), 3200), 700)*.22)*env(t, .01, .06)
def rattle(d, rate, lo=2200, hi=5200):
    t = tl(d+.1); x = np.zeros((2, t.size))
    for _ in range(int(rate*d)):
        i = int(rng.beta(1.2, 2.2)*d*SR); k = tl(.035); c = np.sin(2*np.pi*rng.uniform(lo, hi)*k)*np.exp(-k*170)*rng.uniform(.1, .5); p = rng.uniform(.1, .9); m = min(k.size, t.size-i); x[:, i:i+m] += np.vstack([c*(1-p), c*p])[:, :m]
    return x*.45

CH = [(41, (57, 60, 64, 67)), (45, (55, 60, 64, 69)), (38, (57, 60, 65, 64)), (46, (58, 62, 65, 69))]   # Fmaj9, Am7, Dm9, Bbmaj7
SC = [65, 67, 69, 72, 74, 77, 79, 81, 84, 86, 89]                                                       # F major pentatonic

def fx(name):
    """(time, sound, gain, reverb send, pan) for one room."""
    e = []; a = lambda t, x, g=1., s=.25, p=0.: e.append((t, x, g, s, p))
    if name == 'pins':
        for i, t in enumerate((1.5, 2.5, 3.5, 4.5, 5.5, 6.5)):
            a(t, thud(64+4*i), .8, .1); a(t, marimba(SC[i+2]), 1)
            for k in range(6): a(t+.09*(k+1), marimba(SC[(i+k) % 6+4]), .40*.75**k, .5, (-1)**k*.6)
            a(t+.03, rattle(.55, 70, 900, 2100), .5, .3)
    if name == 'silk':
        for i, (b, c) in enumerate(((1.5, 2.5), (3.5, 4.5), (5.5, 6.4))):
            a(b-.03, rush(.95, 220, 1700, .3), .5, .4); a(b, thud(52), .8, .2)
            for k in range(7): a(c-.05+k*.0625, harp(SC[(k+i) % 11]), .6, .6, -.6+k*.2)
            a(c-.12, rush(.5, 400, 2600, .35), .4, .3)
    if name == 'glass':
        for k in range(1, 14): a(.5+k*.5, bell(SC[(k*4) % 9+2]), .42, .8, math_pan(k))
        for t in (2., 4., 5.6): a(t, rush(.9, 900, 5200, .5), .22, .6); a(t+.45, bell(89, 3), .3, .9); a(t+.46, bell(96, 3), .16, .9, .4)
    if name == 'fuzz':
        a(1, thud(84), .8, .1); a(1.5, thud(76), .6, .1); a(1.6, rattle(.35, 160, 1500, 4200), .5, .2); a(1.6, yip(170, 420, .3), .7, .2)
        a(2.0, yip(480, 700, .12), .8); a(2.12, yip(600, 900, .12), .8)
        for t, q in ((2.7, (420, 520)), (3.1, (520, 400)), (3.5, (380, 820)), (4.5, (420, 980)), (5.0, (520, 860))): a(t, yip(*q), .85, .25)
        for t in (4.0, 5.0, 5.5): a(t, thud(66), .9, .1)
        for k in range(8): a(5.8+k*.0925, hp(rush(.12, 900, 4200, .5), 600), .55, .2, (-1)**k*.6)
        a(6.4, yip(900, 300, .3), .8); a(6.55, marimba(77), .8)
    if name == 'slice':
        for k in range(13): a(1.30+k*.022, swish(), .55, .2, -.7+k*.115)
        for k in range(12): a(2.5+k*.25, marimba(SC[(k*3) % 8+2]-12*(k % 2)), .6, .4, math_pan(k)); a(2.5+k*.25, swish(), .12, .2, -math_pan(k))
        for k in range(13): a(5.95+k*.027, tock(420+k*45), .7, .1, .7-k*.115)
        a(6.4, thud(60), .8, .2)
    if name == 'stairs':
        run = [89, 86, 84, 81, 79, 77, 74, 72, 74, 72, 69, 67, 65, 62, 60, 65]
        for k in range(16): a(k*.5, marimba(run[k]), .95, .35, .25*np.sin(k)); a(k*.5, bell(run[k]+12, 1.2), .16, .6); a(k*.5, thud(92-k*2), .5, .1)
    if name == 'puff':
        for i, t in enumerate((1.5, 2.5, 3.5, 4.5)):
            a(t, thud(74), .8, .1); a(t+.02, inflate(57+(0, 4, 7, 12)[i]), .85, .25, -.6+.4*i)
            for k, m in enumerate((0, 4, 7)): a(t+.25+.0*k, marimba(65+(0, 4, 7, 12)[i]+m), .35, .5, -.6+.4*i)
        for k in range(8): a(5.5+k*.125, harp(SC[k+2]), .5, .6, math_pan(k))
    if name == 'again':
        a(.9, rush(.45, 300, 5200, .95), .5, .2); a(1.35, thud(58), 1.3, .4); a(1.35, rattle(1.5, 130), .9, .5); a(1.35, clap(), .8, .6)
        a(2.4, rattle(1.0, 170, 1800, 4000), .8, .3)
        for k in range(16): a(3.0+k*.125, harp(SC[k % 5+(k//5)*2]), .55, .5, math_pan(k))
        a(5.2, rush(1.4, 300, 5200, .93), .6, .4); a(5.4, rattle(1.1, 190, 1200, 5200)[:, ::-1], .8, .3); a(6.55, thud(56), 1.2, .3); a(6.55, bell(77, 1.4), .5, .7)
    return e

def math_pan(k): return .55*np.sin(k*2.1)
def tock(f):
    t = tl(.09); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.7*t))*np.exp(-t*75)*.5

# what the band plays in each room: kick, clap, hats, bass, keys
BAND = dict(pins=(1, 0, .5, 1, .9), silk=(0, 0, .35, .7, 1.1), glass=(0, 0, 0, .6, 1), fuzz=(1, 1, 1, 1, .8), slice=(1, 1, .8, 1, .7), stairs=(1, 0, .7, .9, .9), puff=(1, 1, 1, 1.1, .9), again=(.0, 0, .4, .7, 1.1))

def score():
    n = ROOM*len(ORDER)*SR; dry = np.zeros((2, n)); wet = np.zeros((2, n)); duck = np.ones(n)
    def add(at, x, g=1., s=.2, p=0.):
        x = np.atleast_2d(x); x = np.vstack([x*np.sqrt(.5*(1-p)), x*np.sqrt(.5*(1+p))])*1.2 if len(x) == 1 else x
        i = (int(at*SR)+np.arange(x.shape[1])) % n    # wraps, so the film loops back into its own opening
        dry[:, i] += x*g; wet[:, i] += x*g*s
    band = []
    for r, name in enumerate(ORDER):
        T = r*ROOM; K, C, H, B, Y = BAND[name]
        for bar, (root, ch) in enumerate(CH):
            t0 = T+bar*2
            for h, d in ((0, .7), (.75, .3), (1.5, .45)): band.append((t0+h, keys(ch, d+.5), .55*Y, .35, 0))
            for h, m, d in ((0, 0, .4), (.75, 0, .2), (1.0, 12, .18), (1.5, 7, .3)): band.append((t0+h, bass(root-(12 if root > 43 else 0), d) if m == 0 else bass(root+m-12, d), .6*B, .02, 0))
            for q in range(4):
                if K and not (bar == 0 and q < 1 and r == 0): add(t0+q*.5, kick(), .62*K, .02); i = int((t0+q*.5)*SR); duck[i:i+int(.26*SR)] = np.minimum(duck[i:i+int(.26*SR)], 1-.5*np.linspace(1, 0, int(.26*SR))**1.5)
                if C and q % 2: add(t0+q*.5, clap(), .5*C, .25)
                if H: add(t0+q*.5+.25, hat(1), .75*H, .1, .25); [add(t0+q*.5+z, hat(), .5*H, .05, -.3) for z in (.125, .375)]
        for t, x, g, s, p in fx(name): add(T+t, x, g, s, p)
        add(T+ROOM-.95, rush(1.45, 240, 4200, .655), .75, .3); add(T+ROOM, thud(48), .8, .3)
    fxd, fxw = dry.copy(), wet.copy(); dry[:] = 0; wet[:] = 0
    for b in band: add(*b)
    dry = fxd*1.0+dry*duck; wet = fxw+wet*duck
    t = tl(1.7); ir = lp(hp(rng.normal(0, 1, (2, t.size)), 250), 6500)*np.exp(-t*4.2); ir /= np.sqrt((ir**2).sum(1, keepdims=True))
    w = fftconvolve(np.concatenate([wet[:, -t.size:], wet], 1), ir, axes=1)[:, t.size:t.size+n]
    x = hp(dry+w*.9, 32); x += lp(hp(x, 400), 3200)*.45+hp(x, 3500)*.6; return np.tanh(x/np.percentile(np.abs(x), 99.8)*.95)

def write(x, path, lufs=-14):
    pipe = lambda *o: subprocess.run([FF, '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *o], input=(x.T*.7).astype(np.float32).tobytes(), capture_output=True, check=True).stderr.decode()
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', pipe('-af', 'ebur128', '-f', 'null', '-'))[-1])
    pipe('-af', f'volume={lufs-i:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=50:level=0,aresample=48000', '-ar', str(SR), path)

if __name__ == '__main__': write(score(), f'{WORK}/score.wav')
