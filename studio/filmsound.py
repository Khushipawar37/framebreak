"""Sound for the long films: a small score each, with every effect on the frame that causes it.

python filmsound.py [film ...]   writes $FB_WORK/audio/<film>.wav
"""
import json, math, os, sys, zlib
import foley, score
from foley import *
SEC = dict(route=24, hush=20, network=20, descent=18, words=24, send=26)
class Track(foley.Track):
    """Clips loop, so their tails wrap round; films end, so theirs are cut."""
    def __call__(s, at, x, g=1., send=.25, pan=0.): x = np.atleast_2d(x); super().__call__(at, x[:, :max(1, s.n-int(at*SR))], g, send, pan)
rnd = lambda a, b: float(score.rng.uniform(a, b))
def tone(f, d, a=.01, r=.2, k=1.6): t = tl(d); return lp(sum(np.sin(2*np.pi*f*n*t)/n**k for n in range(1, 7)), 5000)*env(t, a, r)*.4
def swell(d, lo=150, hi=2400): t = tl(d); x = score.rng.normal(0, 1, (2, t.size)); return lp(hp(x, lo), hi)*np.sin(np.pi*np.clip(t/d, 0, 1))**2*.28
def ping(m): t = tl(1.4); return np.sin(2*np.pi*hz(m)*t)*np.exp(-t*4)*.5+np.sin(2*np.pi*hz(m+12)*t)*np.exp(-t*7)*.2
def sub(m, d, r=1.): return pad((m,), d, 260, .3, r)

def route(a):
    S = json.load(open(f'{WORK}/route.json'))['stops']; C = [(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 66), (45, 57, 61, 64), (47, 54, 59, 66), (43, 50, 59, 62), (45, 52, 61, 64)]
    a(0, pad((38, 50, 57, 64), S[0]+.8, 900, 1.6, 1.2), 1.3, .6); a(.9, swell(3, 80, 900), .8, .4); [a(t, bell(m, 3), .3, 1, p) for t, m, p in ((.5, 81, -.4), (1.6, 86, .4), (2.6, 78, 0))]
    for i, c in enumerate(C):
        d = S[i+1]-S[i]; a(S[i]-.1, pad(c, d+.9, 1500, .35, .8), 1.05, .5); a(S[i], sub(c[0]-12, d+.3), 1.5, .1); n = round(d/.2); st = d/n
        for k in range(n): m = [c[1], c[2], c[3], c[2]+12, c[3], c[2]][k % 6]+12; a(S[i]+k*st, harp(m), (.30 if k % 3 else .46), .5, .6*math.sin(k*.9+i))
        a(S[i]+.05, swell(d*.95, 200, 1800), .55, .2, -.4+.8*(i % 2)); a(S[i+1]-.06, bell(c[3]+12, 2.6), .42, .8); a(S[i+1]-.05, knock(110, 18), .5, .3)
        for k in range(int(d/.4)): a(S[i]+k*.4, kick(), .34, .1); a(S[i]+k*.4+.2, hat(), .45, .1, .3)
    a(S[7]-.1, pad((38, 50, 57, 62, 66), 24.6-S[7], 1700, .3, 2.6), 1.5, .6); a(S[7]+.1, sub(26, 3.4, 2), 1.8, .1); [a(S[7]+.3+k*.28, harp(m), .5, .7, .5*math.sin(k)) for k, m in enumerate((62, 66, 69, 74, 78, 81))]
def hush(a):
    a(0, pad((33, 40), 7.2, 420, 1.5, .5), 2.2, .3); a(0, bed(3000, 8000, .8, .3), .035)
    a(.05, swell(2.1, 500, 5000), .45, .6); [a(t, thud(46), .7, .3) for t in (2.2, 4.0)]; [a(t, bell(m, 3.4), .26, 1, p) for t, m, p in ((.3, 76, -.3), (2.25, 83, .3), (4.05, 71, 0))]; a(2.3, slide(1.5, 300, 1600), .35, .2); a(4.1, slide(1.5, 250, 1200), .35, .2); a(4.7, swell(2.2, 120, 3800), .9, .4)
    B = .5
    for q in range(16):
        t = 5.8+q*B
        if t > 13.6: break
        a(t, kick(), .75, .1); a(t+.25, hat(), .7, .1, .3); q % 2 and a(t, clap(), .38, .25); r = (33, 33, 36, 31)[q//4 % 4]; a(t+.25, bass(r, .22), .6, .05); a(t, bass(r, .18), .5, .05); q % 4 == 0 and a(t, keys([(57, 64, 67, 72), (57, 60, 64, 71), (55, 60, 64, 67), (55, 59, 62, 69)][q//4 % 4], 1.9), .75, .4)
    for i in range(6): a(7.0+i*.13, click(3000+i*260), .7, .4, .7-.25*i); a(7.0+i*.13, slide(.7, 500, 3000), .5, .3, .7-.25*i); a(8.5+i*.14, ping(76+(0, 3, 5, 7, 10, 12)[i]), .14, .6, .6-.2*i); a(13.2+(5-i)*.05+.78, knock(240+40*i, 46), .55, .25)
    a(13.2, swell(.95, 300, 4000), .7, .3); a(14.15, thud(55), 1.3, .5); a(14.2, pad((45, 57, 64, 69, 72), 5.8, 1000, .6, 3), 1.0, .7); [a(15.3+k*.33, bell(m, 3), .20, 1, .3*(-1)**k) for k, m in enumerate((81, 76, 72))]
def network(a):
    a(0, pad((38, 45, 53), 5.6, 700, 1, 1), 1.3, .5); a(0, sub(26, 5.4), 1.6, .1)
    for k in range(27): a(.9+k*.1, marimba(P5[min(11, k//3+k % 3)]+5), .30, .5, .6*math.sin(k*1.3))
    for t0, t1, c, w in ((5.0, 7.0, (41, 48, 57, 60), 900), (8.6, 10.2, (43, 50, 58, 62), 1500), (11.6, 13.0, (45, 52, 61, 64), 2300)):
        a(t0-.1, pad(c, 3.5, w, .5, 1), 1.2, .5); a(t0, swell(t1-t0+.2, 200, w*2.2), .9, .4); [a(t0+rnd(0, t1-t0), click(rnd(2200, 5200)), .20, .4, rnd(-.8, .8)) for _ in range(50)]
        for k in range(9): a(t1+k*.045, bell(P5[(k*5) % 12]+7, 1.8), .16, .9, rnd(-.8, .8))
        a(t1, thud(50), .7, .3)
    for q in range(int(8.4/.5)): t = 5+q*.5; a(t, kick(), .42, .1); a(t+.25, hat(), .5, .1, .3); a(t, bass((29, 31, 33)[min(2, int(q/6.5))], .4), .42, .05)
    a(13.05, thud(60), 1.6, .5); a(13.1, pad((38, 50, 57, 62, 66, 69), 7.2, 2000, .15, 3), 1.5, .6); [a(13.15+k*.09, bell(m, 3), .4, .9, .4*math.sin(k)) for k, m in enumerate((74, 78, 81, 86))]; [a(15.4+k*.4, harp(m), .34, .7, .5*math.sin(k)) for k, m in enumerate((62, 66, 69, 74, 78, 74, 69, 66, 62, 66))]
def descent(a):
    D = json.load(open(f'{WORK}/descent.json')); a(0, pad((57, 64, 69, 73), 5.4, 1300, 1, 1), 1.0, .5); a(1.5, swell(.9, 400, 3000), .4, .3)
    for k, t in enumerate((2.35, 2.79, 3.22)): a(t, knock(260+40*k, 34), 1.2*.45**k, .4)
    for i in range(1, 12): a(3.0+i*.035, marimba(64+(0, 2, 4, 7, 9)[i % 5]), .22, .3, .7*math.sin(i))
    a(3.72, bell(81, 2.2), .5, .7); t = tl(9.); u = np.clip(t/8.6, 0, 1); roll = lp(hp(score.rng.normal(0, 1, (2, t.size)), 70), 520)*np.interp(t, (0, .5, 3.2, 5, 7.5, 9), (0, .7, 1, .6, .12, 0))*(1+.35*np.sin(2*np.pi*np.cumsum(9-6*u)/SR)); a(5.0, roll, .30, .15)
    C = [(45, 57, 61, 64), (42, 54, 57, 61), (38, 50, 57, 62), (40, 52, 56, 59)]
    for q in range(23):
        t0 = 5+q*.4; v = D[min(len(D)-1, int(t0*30))]/2.3; c = C[q//6 % 4]; q % 6 == 0 and (a(t0, pad(c, 3.1, 1300, .3, .8), 1.0, .5), a(t0, sub(c[0]-12, 2.6), 1.2, .1)); a(t0, kick(), .36, .1); a(t0+.2, hat(), .45, .1, .3)
        deg = round(v*14); a(t0, marimba(57+12*(deg//5)+(0, 2, 4, 7, 9)[deg % 5]), .55, .5, .3*math.sin(q)); a(t0+.2, marimba(57+12*(max(0, deg-1)//5)+(0, 2, 4, 7, 9)[max(0, deg-1) % 5]), .32, .5, -.3*math.sin(q))
    a(14.1, pad((45, 57, 61, 64, 69), 4.2, 1900, .3, 2.4), 1.4, .6); a(14.1, thud(55), .8, .4); [a(14.3+k*.22, bell(m, 3), .30, .9, .4*math.sin(k)) for k, m in enumerate((69, 73, 76, 81))]
def words(a):
    T = [5.2]                                          # the same clock the picture runs on
    for i in range(9): T.append(T[-1]+(6.2 if i == 0 else 2.5 if i == 1 else max(.62, 1.25-i*.1)))
    a(0, pad((52, 59, 64, 68), 3.2, 1500, .4, .8), .9, .4); a(.25, slide(.6), .5, .2); a(.45, slide(.6), .5, .2); a(2.4, slide(.5), .5, .2)
    [a(2.9+i*.16, marimba((64, 66, 68, 71, 73, 76, 78)[i]), .5, .3, -.5+i*.16) for i in range(7)]; C = [(40, 56, 59, 64), (45, 57, 61, 64), (37, 56, 61, 64), (42, 57, 61, 66), (40, 56, 59, 68), (45, 57, 64, 69), (47, 59, 63, 66), (47, 57, 63, 66), (40, 56, 59, 64)]
    for i in range(9):
        L_, c = T[i+1]-T[i], C[i]; land = T[i]+L_*.8; a(T[i], pad(c, L_+.5, 1500, .1, .4), .95, .4)
        if i == 0: a(T[0]+.15, swell(1.9, 500, 4200), .5, .4); [a(T[0]+L_*(.47+k*.025), marimba(71-2*k), .5, .3, .2) for k in range(6)]
        else: a(T[i], slide(max(.2, L_*.3), 700, 4200), .5, .3)
        a(land, knock(300, 38), 1.0, .3); a(land, bell(c[3]+12, 2), .36, .7); a(land, swell(.7, 300, 5200), .8, .3); a(land, thud(58), .7, .2)
    t = T[0]
    while t < T[9]-.05: k = round((t-T[0])/.31); a(t, kick(), .5, .1) if k % 2 == 0 else a(t, hat(), .8, .1, .3); a(t, bass(28 if (k//8) % 2 == 0 else 33, .2), .42, .05) if k % 2 == 0 else None; t += .31
    a(T[9]+.05, pad((40, 52, 59, 64, 68, 71), 24.3-T[9], 1900, .2, 2.4), 1.4, .6); [a(T[9]+.6+k*.14, bell(m, 3), .30, .9, .4*math.sin(k)) for k, m in enumerate((64, 68, 71, 76, 80, 83))]
def send(a):
    for k in range(10): a(.55+k*.14, click(rnd(2600, 3600)), .6, .15, -.2+.04*k)
    a(0, pad((53, 60, 65, 69), 4.6, 1300, .6, .8), .9, .4); a(2.6, knock(420, 60), 1., .2); a(2.72, glide_up(), .7, .3); a(4.2, pad((50, 57, 62, 65), 3.3, 1100, .3, .6), 1.0, .4); [a(4.3+k*.1, click(rnd(1800, 5600)), .42, .4, rnd(-.5, .5)) for k in range(14)]; a(5.6, knock(330, 50), 1.2, .4); a(5.64, knock(180, 40), .9, .3); [a(6.8+k*.07, marimba(72+(0, 4, 7, 9, 12)[k]), .6, .4, -.5+k*.25) for k in range(5)]
    C = [(46, 53, 62, 65), (48, 55, 64, 67), (41, 53, 60, 69), (50, 57, 62, 65)]
    for q in range(30):
        t = 7.3+q*.5; c = C[q//4 % 4]; q % 4 == 0 and (a(t, pad(c, 2.4, 1600, .15, .5), .85, .4), a(t, sub(c[0]-12, 1.9, .3), .9, .1)); wet = 12.2 < t < 16.4; f = (lambda x: lp(np.atleast_2d(x), 700)*1.3) if wet else (lambda x: x)
        a(t, f(kick()), .5, .1); a(t+.25, f(hat()), .6, .1, .3); [a(t+j*.125, f(harp(c[1+(j+q) % 3]+12)), .28, .4, .5*math.sin(q+j)) for j in range(4)]
    a(7.3, swell(2.2, 300, 4200), .8, .4); a(9.4, ping(84), .45, .8); a(9.62, ping(84), .25, .8); a(9.5, swell(1.2, 200, 1500), .6, .2); a(10.6, glide_up(), .5, .5); a(12.0, bed16(4.8), .9, .1); [a(rnd(12.4, 16.2), bubble(), rnd(.25, .5), .3, rnd(-.6, .6)) for _ in range(20)]; a(13.2, whale(), .8, 1.2, -.2); a(16.8, sub(29, 2.2, .6), 1.4, .1); [a(17.3+k*.11, ping((88, 93, 91, 96)[k % 4]), .10, .3, rnd(-.7, .7)) for k in range(12)]; a(18.7, swell(1.8, 300, 3500), .6, .3); a(20.95, ping(84), .4, .8); a(21, swell(1.4, 300, 4600), .8, .4)
    [a(22.05+k*.05, marimba(84-(0, 3, 5, 8, 12)[k]), .5, .4, -.5+k*.25) for k in range(5)]; a(22.7, knock(330, 50), 1.1, .4); [a(22.8+k*.08, click(rnd(1800, 5600)), .35, .4) for k in range(8)]; a(23.5, bell(81, 2.6), .7, .7); a(23.62, bell(86, 2.6), .6, .7); a(22.3, pad((41, 53, 60, 65, 69), 3.9, 1700, .3, 2), 1.3, .6)
def glide_up(): t = tl(.35); return glide(380+900*(t/.35)**2)*np.sin(np.pi*t/.35)*.4
def bed16(d): t = tl(d); return lp(score.rng.normal(0, 1, (2, t.size)), 260)*env(t, .6, .7)*.35
def whale(): t = tl(2.6); f = 170+110*np.sin(np.pi*t/2.6)**2+14*np.sin(2*np.pi*5*t)*np.clip(t-1.2, 0, 1); p = 2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.4*np.sin(2*p)+.2*np.sin(3*p))*np.sin(np.pi*t/2.6)**1.5*.3

if __name__ == '__main__':
    os.makedirs(f'{WORK}/audio', exist_ok=True)
    for f in sys.argv[1:] or SEC:
        foley.L = SEC[f]; score.rng = np.random.default_rng(zlib.crc32(f.encode())); a = Track(); globals()[f](a); write(a.out(), f'{WORK}/audio/{f}.wav', -15)
