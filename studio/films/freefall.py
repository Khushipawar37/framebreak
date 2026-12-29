"""FREEFALL. Orion comes home, seen through its own window. 90 BPM: one beat = 16 frames."""
S = lambda src, t, frames, a, b=None, **k: dict(src=src, **{'in': t, 'from': a, 'to': b or a}, frames=frames, **k)
shots = [
 S('helene_30', 1, 112, (.5, .62, 1), (.5, .60, .86), speed=1.5, look='orbit', fadein=36),
 S('orion_14', .3, 64, (.52, .42, .92), (.50, .40, .84), look='haze', shake=5, flash=.35),
 S('orion_14', 7.6, 48, (.5, .40, .96), (.5, .38, .86), look='haze', shake=12),
 S('orion_14', 10.4, 32, (.5, .55, .96), (.5, .55, .90), look='haze', shake=8),
 S('orion_14', 17.8, 96, (.52, .42, .98), (.50, .38, .78), speed=[(0, 1), (.6, 1), (1, .45)], look='haze', shake=16, flash=.3),
 S('orion_505', 2, 112, (.42, .42, .90), (.42, .42, .74), look='haze', fadein=10),
 S('orion_550', 6.2, 48, (.46, .55, .90), (.46, .55, .80), look='haze', shake=4),
 S('orion_550', 11, 112, (.50, .52, .96), (.50, .56, .88), speed=[(0, .8), (.35, 1.8), (1, 1.6)], look='haze', shake=6, flash=.25),
 S('orion_550', 44, 80, (.52, .48, .94), (.50, .48, .86), look='haze', shake=2),
 S('orion_640', .5, 112, (.46, .46, .94), (.44, .46, .80), speed=.8, look='haze', tail=20),
 S('splashv_2', 3, 80, (.5, .50, .80), (.5, .52, .92), look='cold', tail=16),
 S('splashv_134', 4, 64, (.55, .52, .96), look='cold', speed=1.5),
 S('splashv_134', 12.5, 48, (.60, .42, .70), (.62, .44, .62), look='cold'),
 S('splashv_134', 27, 144, (.42, .62, .60), (.42, .62, .44), look='cold', fadeout=48),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    T = [n/24 for n in N]; E = T[-1]; m = Q.Mix(E); d = Q.Mix(E); hush, bloom, sea = T[5], T[7], T[10]
    m.add(Q.pad([33, 45, 52, 57], T[1]+.3, 520, 2, .2), 0, .8, .6); d.add(Q.riser(3), T[1]-3, .45, .3)
    d.add(Q.sample('aud/orion_plasma.wav', .3, hush-T[1], .02, .4), T[1], .32, .15)  # the capsule's own microphone
    d.add(Q.boom(3), T[1], 1.1, .4); m.add(Q.braam(21, 3.4), T[1], .9, .4); d.add(Q.rumble(hush-T[1], .1, .25), T[1], .7, .05)
    beat = 2/3; t = T[1]; k = 0
    while t < hush-.05:
        d.add(Q.taiko(58 if k % 4 == 0 else 88, .7), t, .75 if k % 4 == 0 else .34, .25); m.pump(t, .4)
        for j in range(4): m.add(Q.pulse([33, 45, 40, 45][j], .15, 1100+90*k), t+j*beat/4, .40, .15, .3*(-1)**j)
        t += beat; k += 1
    m.add(Q.pad([33, 45, 52, 60, 64], hush-T[2], 1300, .5, .2), T[2], .9, .4)
    for q in (2, 3, 4): d.add(Q.boom(2), T[q], .6, .3)
    d.add(Q.riser(2.6), hush-2.6, .6, .3)
    # the roar stops
    d.add(Q.boom(4, 100, 26), hush, .7, .9); d.add(Q.wind(sea-hush+1, .6, 2), hush, .9, .1)
    for i, n in enumerate((76, 72, 69)): m.add(Q.piano(n, 4, .8), hush+.7+i*1.33, .42, 1.1, .2*(-1)**i)
    d.add(Q.riser(1.7, 200, 3800), bloom-1.7, .45, .3); d.add(Q.boom(3), bloom, .95, .5); d.add(Q.whoosh(.9), bloom-.3, .7, .3)
    ch = [([29, 41], [57, 60, 65, 69], 77), ([24, 36], [55, 60, 64, 67], 76), ([31, 43], [55, 59, 62, 67], 74), ([33, 45], [57, 60, 64, 69], 76)]
    t = bloom; i = 0
    while t < sea+5:
        lo, hi, top = ch[i % 4]; L = 3.4
        m.add(Q.pad(hi, L, 1700, .5, .8), t, .95, .6); m.add(Q.pad(lo, L, 420, .2, .7), t, .9, .2); m.add(Q.strings(top, L, 2800, .5, .8), t, .8, .9)
        if t < sea:
            for j in range(4): d.add(Q.taiko(60 if j == 0 else 92, .8), t+j*beat, .5 if j == 0 else .2, .4)
        t += 4*beat; i += 1
    d.add(Q.wind(E-sea, 1.5, 3), sea, 1.4, .1); d.add(Q.boom(3, 70, 28), T[13], .5, .8)
    m.add(Q.pad([29, 41, 53, 57, 60], E-T[12], 700, 1, 3), T[12], .7, .8)
    for i, n in enumerate((77, 72, 69, 65)): m.add(Q.piano(n, 4.5, .8), T[13]+.4+i*1.2, .4, 1.2, .2*(-1)**i)
    d.out(path, m, env=[(0, -4), (T[1]-.02, -3), (T[1], 5.5), (hush, 6.5), (hush+.1, -4), (bloom-.02, -2), (bloom, 0), (sea, 0), (sea+4, -3), (E, -3)])

FILM = dict(shots=shots, score=score, titles=[
 dict(text='FREEFALL', at=N[5]+20, len=80, size=250, wdth=125, wght=300, track=22, y=.72, drift=.03, out=18, **{'in': 14}),
 dict(text='Orion returns from the Moon', at=30, len=70, size=34, wdth=100, wght=500, y=.22, out=16, **{'in': 16}),
])
