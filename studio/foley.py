"""Eight seconds of sound for each stand-alone clip, synthesised and timed to its picture.

python foley.py [clip ...]   writes $FB_WORK/audio/<clip>.wav
"""
import os, sys, zlib
import score
from score import *
L = 8

class Track:
    def __init__(s): s.n = L*SR; s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n))
    def __call__(s, at, x, g=1., send=.25, pan=0.):
        x = np.atleast_2d(x); x = np.vstack([x*np.sqrt(.5*(1-pan)), x*np.sqrt(.5*(1+pan))])*1.2 if len(x) == 1 else x
        i = (int(at*SR)+np.arange(x.shape[1])) % s.n; np.add.at(s.dry, (slice(None), i), x*g); np.add.at(s.wet, (slice(None), i), x*g*send)
    def out(s, room=2.2, tone=5200):
        t = tl(room); ir = lp(hp(score.rng.normal(0, 1, (2, t.size)), 220), tone)*np.exp(-t*6.5/room); ir /= np.sqrt((ir**2).sum(1, keepdims=True)); w = fftconvolve(np.concatenate([s.wet[:, -t.size:], s.wet], 1), ir, axes=1)[:, t.size:t.size+s.n]
        x = hp(s.dry+w, 35); x += lp(hp(x, 400), 3200)*.3; return np.tanh(x/np.percentile(np.abs(x), 99.85)*.9)

def R(a, b, n=None): return score.rng.uniform(a, b, n)
def bed(lo, hi, depth=.4, rate=.25, seed=0.):
    """Eight seconds of band noise that breathes and loops without a click."""
    f = int(.5*SR); x = lp(hp(score.rng.normal(0, 1, (2, L*SR+f)), lo), hi); k = np.linspace(0, 1, f); x[:, :f] = x[:, :f]*np.sqrt(k)+x[:, -f:]*np.sqrt(1-k); x = x[:, :L*SR]; t = tl(L); x /= x.std()
    return x*(1-depth+depth*np.sin(2*np.pi*(max(1, round(rate*L))/L)*t+np.array([[0], [.9]])+seed))*.12
def pad(ms, d, bright=1100, a=1.2, r=1.6):
    t = tl(d); X = np.zeros((2, t.size))
    for m in ms:
        for c in (-.07, .0, .08): f = hz(m+c); ph = R(0, 6.28); v = sum(np.sin(2*np.pi*f*k*t+ph*k)/k**1.5 for k in range(1, 7)); p = .5+c*4; X += np.vstack([v*(1-p), v*p])
    return lp(X, bright)*env(t, a, r)*.10
def piano(m, d=2.6, v=1.):
    t = tl(d); f = hz(m); x = sum(np.sin(2*np.pi*f*n*np.sqrt(1+.0004*n*n)*t)*np.exp(-t*(1.0+n*.7))/n**1.45 for n in range(1, 10)); return (x*env(t, .004, .3)+lp(nz(t), 900)*np.exp(-t*70)*.25)*.42*v
def knock(f=300, q=40, body=.5): t = tl(.35); return (np.sin(2*np.pi*f*t)*np.exp(-t*q)+.5*np.sin(2*np.pi*f*2.6*t)*np.exp(-t*q*1.8)+body*np.sin(2*np.pi*f*.42*t)*np.exp(-t*q*.6)+lp(nz(t), 3500)*np.exp(-t*220)*.5)*.5
def click(f=4200): t = tl(.03); return (np.sin(2*np.pi*f*t)*.6+hp(nz(t), 3000)*.5)*np.exp(-t*260)
def slide(d, lo=500, hi=2600): t = tl(d); return lp(hp(nz(t), lo), hi)*np.sin(np.pi*t/d)**1.2*.3
def chirp(): d = R(.07, .16); t = tl(d); f0 = R(2600, 4300); return glide(f0*(1+R(-.2, .25)*np.sin(np.pi*t/d)+.05*np.sin(2*np.pi*40*t)))*np.sin(np.pi*t/d)**2*.14
def bubble(): d = R(.05, .14); t = tl(d); return glide(R(300, 900)*(1+1.1*t/d))*np.sin(np.pi*t/d)*np.exp(-t*12)*.3
def crackles(d, n, lo=1200): t = tl(d); x = np.zeros((2, t.size)); ii = score.rng.integers(0, t.size-600, n); [x.__setitem__((slice(None), slice(i, i+500)), x[:, i:i+500]+score.rng.normal(0, 1, 500)*np.exp(-np.arange(500)/R(12, 60))*R(.1, 1)**2*R(.4, 1, (2, 1))) for i in ii]; return hp(x, lo)*.5
P5 = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84]     # A minor pentatonic

def chess(a):
    a(0, pad((38, 45, 53, 57), 8.6, 700), 1.3); [a(k*.5, click(2600), .22 if k % 2 else .3, .5, .4) for k in range(16)]
    a(1.3, slide(1.6, 350, 1500), 1.1, .2); a(2.88, knock(210, 32), 1.1, .5); a(2.9, bell(69, 2.6), .35, .8); a(4.5, rush(1.2, 160, 900, .9), .3); a(5.68, knock(170, 24), 1.5, .5); a(6.08, knock(190, 34), .7, .4); a(6.45, knock(200, 40), .35, .4); a(5.7, pad((26, 38), 2.2, 400, .02, 1.6), 2.2); a(6.6, slide(.7, 300, 1200), .4)
def vinyl(a):
    a(0, bed(60, 220, .1), .4, 0); a(1.9, slide(.8, 800, 2600), .25); a(2.88, thud(80), .8, .1); a(2.9, crackles(5.0, 260), .55, .1); f = lambda x: lp(hp(np.atleast_2d(x), 180), 3600)
    for b, (r, c) in enumerate(((45, (55, 60, 64, 67)), (50, (53, 57, 60, 64)))):
        t0 = 3.0+b*2.5
        for q in (0, .94, 1.56): a(t0+q, f(keys(c, 1.2)), .8, .3)
        for q, m in ((0, r), (.94, r), (1.25, r+7), (1.87, r+12)): a(t0+q, bass(m-12, .4), .6, .05)
        for q in range(4): a(t0+q*.625, f(kick()) if q % 2 == 0 else f(clap()), .7 if q % 2 == 0 else .5, .15); a(t0+q*.625+.33, hat(), .5, .1, .3)
def diamond(a):
    a(0, pad((57, 64, 69, 76), 8.8, 2600), 1.1, .6); a(0, bed(4000, 9000, .7, .5), .12); [a(k*.25+R(0, .05), bell(P5[score.rng.integers(5, 12)]+12*score.rng.integers(0, 2), 2.2), R(.12, .42), .9, R(-.8, .8)) for k in range(32)]; a(0, pad((33, 45), 8.5, 300), 1.2)
def lanterns(a):
    a(0, pad((50, 57, 62, 66), 4.8), 1.3, .5); a(4, pad((47, 55, 62, 66), 4.8), 1.3, .5); a(0, bed(90, 420, .5), .5); a(0, bed(4200, 5200, .8, 1.5), .06)
    for k, m in enumerate((74, 78, 81, 86, 83, 81, 78, 74, 71, 74, 78, 83, 81, 78, 76, 74)): a(k*.5, harp(m), .55, .7, .5*np.sin(k*1.7))
    for t in (.8, 3.1, 5.6): a(t, rush(1.6, 160, 700, .4), .30, .3, R(-.5, .5))
def saturn(a):
    a(0, pad((26, 33, 38), 9, 420), 2.6, .5); a(0, pad((50, 57, 64, 69), 9, 1300, 3, 3), .8, .8); a(0, bed(40, 160, .5), 1.1, .2); [a(t, bell(m, 4), .3, 1., p) for t, m, p in ((.6, 81, -.5), (2.7, 88, .5), (4.6, 76, -.2), (6.5, 93, .6))]; [a(R(3.5, 7.5), thud(R(42, 60)), .35, .6, R(-.8, .8)) for _ in range(6)]; a(4.4, rush(3.2, 120, 1500, .8), .4, .4)
def boat(a):
    a(0, bed(120, 900, .75, .25), 1.3, .2); a(0, bed(900, 4500, .85, .25, .8), .5, .2); [a(R(0, 8), bubble(), R(.2, .5), .3, R(-.5, .5)) for _ in range(22)]; a(0, pad((53, 60, 65, 69), 4.8), .9, .5); a(4, pad((50, 57, 65, 69), 4.8), .9, .5)
    for k, m in enumerate((77, 76, 72, 69, 72, 76, 77, 81, 79, 77, 74, 69)): a(k*.6667, harp(m), .5, .6, .3*np.sin(k))
def rain(a):
    a(0, bed(1400, 9000, .12, .4), .85, .1); a(0, bed(250, 900, .2, .25), .45, .2); [a(R(0, 8), knock(R(900, 2200), 120, .1), R(.05, .28), .2, R(-.9, .9)) for _ in range(90)]; t = tl(4.2); a(2.0, np.vstack([lp(nz(t), 150), lp(nz(t), 150)])*env(t, .25, 3.2)*np.exp(-t*.5)*5, .9, .5)
    for t0, c in ((0, (48, 55, 63, 70)), (2, (44, 56, 60, 67)), (4, (41, 56, 63, 67)), (6, (43, 53, 59, 65))): a(t0, keys(c, 2.6), .75, .5); a(t0+1.25, keys(c[2:], 1.4), .35, .5)
def door(a):
    a(0, bed(250, 1100, .7, .25), 1.0, .2); a(0, bed(3000, 7000, .8, .4), .12); t = tl(3.2); z = t/3.2; f = 150+90*np.sin(z*5)+50*z; buzz = np.sign(np.sin(2*np.pi*np.cumsum(f*.35*(1+.6*np.abs(lp(nz(t), 9)*30)))/SR)); a(1.75, hp(lp(buzz, 1600), 260)*env(t, .3, .8)*np.abs(np.sin(z*9))**.6*.10, 1., .4); a(1.62, knock(420, 70), .8, .3)
    a(2.0, pad((57, 64, 71, 76, 81), 6.2, 3200, 2.6, 1.4), 1.5, .8); [a(2.6+k*.32, bell(P5[(k*5) % 7+5]+12, 2.4), .10+.02*k, .9, R(-.7, .7)) for k in range(15)]; a(1.9, pad((33, 45), 6.3, 260, 2, 1.4), 1.8)
def balloons(a):
    a(0, bed(180, 700, .5, .25), .55, .2)
    for t0, p, g in ((.3, -.3, .9), (3.4, .5, .5), (5.6, -.1, .7)): t = tl(1.3); a(t0, lp(hp(nz(t), 120), 1500)*env(t, .06, .35)*(1+.3*lp(nz(t), 14)*8), .55*g, .3, p)
    a(0, pad((55, 62, 67, 71), 4.9), 1.2, .5); a(4, pad((52, 60, 67, 72), 4.9), 1.2, .5); [a(k*.5, harp(m), .5, .6, .4*np.sin(k)) for k, m in enumerate((79, 74, 71, 74, 79, 83, 81, 79, 76, 79, 84, 83, 79, 76, 74, 71))]; [a(R(0, 8), chirp(), .35, .8, R(-.8, .8)) for _ in range(9)]
def jelly(a):
    a(0, bed(50, 260, .5, .25), 1.6, .3); a(0, pad((45, 52, 59, 64, 71), 9, 1000, 2.5, 2.5), 1.6, .8); [a(R(0, 8), bubble(), R(.15, .5), .6, R(-.8, .8)) for _ in range(34)]
    for i in range(5):
        for k in range(6):
            t = (k+.22-(i*.37 % 1))/.55
            if 0 <= t < 8: a(t-.1, pad((40+(0, 7, 12, 16, 19)[i],), 1.5, 500, .25, .9), 1.5, .5, (-.1, .6, -.6, .3, -.3)[i]); a(t, bell(64+(0, 7, 12, 14, 19)[i], 2.4), .10, 1., (-.1, .6, -.6, .3, -.3)[i])
def watch(a):
    for k in range(32): a(k*.25, click(5200 if k % 2 else 3900), .8, .15, .2); a(k*.25+.012, knock(1900 if k % 2 else 1500, 170, .1), .35, .2, .1); a(k*.25+.03, click(7600), .25, .1, -.2)
    a(0, pad((50, 57, 62, 69), 9, 900, 2, 2), 1.0, .6); [a(t, bell(m, 3), .28, .9) for t, m in ((0, 74), (2, 81), (4, 78), (6, 86))]; a(0, pad((26, 38), 9, 260), 1.4)
def donut(a):
    B = 60/120
    for k in range(16): a(k*B, kick() if k % 2 == 0 else clap(), .6 if k % 2 == 0 else .45, .1); a(k*B+B/2, hat(k % 4 == 3), .5, .1, .3)
    for b, (r, c) in enumerate(((41, (65, 69, 72, 76)), (38, (62, 65, 69, 72)), (43, (62, 65, 70, 74)), (36, (64, 67, 70, 74)))): a(b*2, keys(c, .5), .8); a(b*2+.75, keys(c, .5), .7); a(b*2+1.5, keys(c, .4), .6); a(b*2, bass(r, .5), .8, .03); a(b*2+.75, bass(r, .3), .7, .03); a(b*2+1.25, bass(r+7, .3), .7, .03)
    [a(.5+k*.28, yip(R(130, 190), R(210, 300), .24), .5, .2, R(-.4, .4)) for k in range(8)]; a(2.9, rattle(2.2, 150, 2600, 6200), 1.1, .2)
    for k, m in enumerate((77, 0, 81, 84, 0, 81, 77, 0, 79, 0, 82, 86, 84, 0, 88, 89)): m and a(k*.5, marimba(m), .7, .3, .2*np.sin(k*2))
def domino(a):
    n = 245; a(.0, bed(150, 500, .0), .0); a(0, slide(.95, 200, 900), .5)
    for i in range(n): u = i/n; a(.93+6.0*u**.80, tock(620+900*u+R(-60, 60)), .62*(1-.35*u), .22, .8*np.sin(u*28.9)*(1-u))
    for k in range(12): a(1+k*.5, marimba(P5[k]-12), .5, .4); a(1+k*.5, bass(33+(0, 0, 3, 3, 5, 5, 7, 7, 8, 8, 10, 10)[k], .4), .5, .03)
    a(6.95, knock(260, 20), .9, .5); a(7.0, bell(81, 2), .5, .8); a(7.0, bell(88, 2), .4, .8)
def piano_(a):
    from clips.piano import notes
    for t, d, m in notes(): mel = d > .6; a(t, piano(m, 3. if mel else 2.2, 1. if mel else .5), .95, .45, (m-60)/50); a(t, knock(140, 60, .2), .03, .1)
    a(0, bed(100, 300, .1), .08)
def city(a):
    a(0, bed(60, 260, .3), 1.3, .2); a(0, bed(500, 1800, .5, .25), .25, .3); [a(R(0, 7), rush(R(1.2, 2.2), 180, 1200, .5), R(.12, .28), .4, R(-.9, .9)) for _ in range(9)]; t = tl(.7); a(5.1, lp(np.sin(2*np.pi*311*t)+np.sin(2*np.pi*392*t), 900)*env(t, .03, .3)*.12, .35, 1., .6)
    for t0, c in ((0, (46, 56, 61, 65)), (2, (51, 55, 61, 66)), (4, (44, 55, 60, 63)), (6, (49, 53, 60, 63))): a(t0, keys(c, 2.4), .8, .5); a(t0, bass(c[0]-12, 1.2), .6, .05); [a(t0+q*.5, hat(q % 2), .35, .2, .3) for q in range(4)]
    for t0, m, d in ((.5, 77, .5), (1, 80, .9), (2.5, 78, .4), (3, 73, 1.), (4.5, 75, .5), (5, 80, .5), (5.5, 84, 1.1), (7, 80, .8)): t = tl(d+.3); a(t0, lp(np.tanh(np.sin(2*np.pi*hz(m-12)*t+.05*np.sin(2*np.pi*5.2*t)*np.clip(t*2, 0, 1)*4)*2), 1500)*env(t, .05, .25)*.16, .9, .8, -.2)
def lotus(a):
    a(0, bed(300, 1400, .6, .4), .28, .2); [a(R(0, 8), chirp(), R(.3, .8), .7, R(-.9, .9)) for _ in range(30)]; [a(R(0, 8), bubble(), .25, .5, R(-.6, .6)) for _ in range(8)]; a(0, pad((48, 55, 60, 64), 9, 800, 3, 2.5), 1.2, .5); a(2.5, pad((67, 72, 76, 79), 6, 2600, 2.5, 2), 1.1, .7)
    [a(.5+k*.42, harp((60, 64, 67, 71, 72, 76, 79, 83, 84, 88, 91, 88, 84, 79, 76, 72, 67)[k]), .6, .6, .5*np.sin(k*1.3)) for k in range(17)]
def cabin(a):
    a(0, bed(220, 800, .75, .25), .9, .3); a(0, bed(900, 2200, .9, .25, 1.), .15, .3); a(0, crackles(7.9, 90, 700), .28, .1, .2); a(0, pad((45, 52, 57, 60), 4.8, 700), .8, .5); a(4, pad((41, 53, 57, 60), 4.8, 700), .8, .5)
    for k, m in enumerate((81, 84, 88, 84, 86, 84, 81, 79, 81, 77, 81, 84, 83, 80, 76, 80)): a(k*.5, bell(m, 1.8), .5, .6, .3*np.sin(k*1.9))
def cranes(a):
    a(0, bed(300, 1200, .6, .25), .5, .2); koto = [62, 63, 67, 69, 70, 74, 75, 79, 81, 82, 86]
    for i in range(6):
        for k in range(8): t = tl(.13); a((k*1.02+i*.17) % 8, hp(lp(nz(t), 4200), 700)*np.sin(np.pi*t/.13)**2, R(.10, .28), .2, -.8+i*.32)
    for k, j in enumerate((5, 8, 7, 5, 4, 3, 5, 0, 5, 8, 10, 8, 7, 5, 4, 5)): a(k*.5, harp(koto[j]), .8, .5, .3*np.sin(k)); k % 4 == 2 and a(k*.5+.25, harp(koto[j]+12), .3, .6)
    a(0, pad((38, 45, 50), 9, 500, 1.5, 1.5), 1.2, .4); [a(t, thud(62), 1., .7) for t in (0, 4, 4.5)]
def beans(a):
    for k in range(170): t = .75+score.rng.beta(1.7, 2.1)*5.2; a(t, knock(R(700, 1700), R(70, 130), .25), R(.12, .5), .15, R(-.6, .6))
    [a(R(.8, 3.6), bell(R(84, 92), .8), R(.05, .16), .2, R(-.4, .4)) for _ in range(16)]
    for b, (r, c) in enumerate(((43, (58, 62, 65, 69)), (36, (58, 62, 64, 69)), (41, (57, 60, 64, 67)), (46, (57, 62, 65, 69)))): a(b*2, keys(c, 1.2), .7, .3); a(b*2+1.25, keys(c, .6), .5, .3); [a(b*2+q*.5, bass(m, .42), .6, .03) for q, m in enumerate((r, r+4, r+7, r+9))]; [a(b*2+q*.5+(.33 if q % 2 else 0), hat(q % 2), .35, .1, .2) for q in range(4)]
def lens(a):
    a(0, pad((33, 45, 52), 9, 380, 1.5, 1.5), 1.8, .4); a(0, pad((64, 69, 76), 9, 1800, 3, 2), .5, .8); [a(1.0+k*.06, click(2300), .22, .1, -.2) for k in range(40)]
    for t, g in ((1.6, 1.), (2.5, .8), (3.5, 1.), (4.5, .7), (6.3, 1.)): a(t, slide(.38, 1400, 6000), .8*g, .2); a(t+.02, click(3300), 1.*g, .2); a(t+.36, knock(900, 110, .3), .8*g, .3); [a(t+.05+k*.03, click(5200+200*k), .25*g, .2) for k in range(9)]
    a(5.6, rush(2.3, 160, 2600, .9), .5, .4)
CLIPS = dict(chess=chess, vinyl=vinyl, diamond=diamond, lanterns=lanterns, saturn=saturn, boat=boat, rain=rain, door=door, balloons=balloons, jelly=jelly, watch=watch, donut=donut, domino=domino, piano=piano_, city=city, lotus=lotus, cabin=cabin, cranes=cranes, beans=beans, lens=lens)

if __name__ == '__main__':
    os.makedirs(f'{WORK}/audio', exist_ok=True)
    for n in sys.argv[1:] or CLIPS: score.rng = np.random.default_rng(zlib.crc32(n.encode())); k = Track(); CLIPS[n](k); write(k.out(), f'{WORK}/audio/{n}.wav', -15)
