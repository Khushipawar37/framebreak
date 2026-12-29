"""OVERVIEW. Slow orbits, real time bent gently. 72 BPM: one beat = 20 frames."""
def S(src, t, frames, a, b, **k): return dict(src=src, **{'in': t, 'from': a, 'to': b}, frames=frames, look='orbit', **k)
shots = [
 S('earth_1868', .2, 140, (.5, .50, .98), (.48, .56, .82), speed=1.6, fadein=50, tail=40, rot=(0, 0)),
 S('earth_290', .2, 120, (.5, .46, .84), (.52, .50, .72), speed=2, tail=40, rot=(3, -3)),
 S('earth_3050', .2, 120, (.46, .46, .82), (.52, .48, .74), speed=2, tail=30, rot=(-6, 2)),
 S('earth_1674', .2, 100, (.62, .52, .56), (.58, .5, .72), speed=2, tail=30, rot=(8, -4)),
 S('helene_120', .2, 160, (.44, .66, .82), (.44, .70, .62), speed=1.8, tail=40, rot=(0, 0)),
 S('earth_685', .2, 80, (.6, .45, .60), (.45, .5, .72), speed=2.2, tail=30, rot=(-9, 6)),
 S('earth_2065', .2, 120, (.5, .48, .98), (.5, .50, .86), speed=1.8, tail=40, rot=(0, 0)),
 S('earth_90', .2, 200, (.5, .58, .92), (.5, .66, .78), speed=1.5, rot=(2, -5), fadeout=70),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    E = N[-1]/24; m = Q.Mix(E); d = Q.Mix(E); bar = 80/24
    ch = [([33, 45], [57, 64, 68, 71]), ([29, 41], [57, 60, 64, 67]), ([36, 48], [55, 60, 64, 71]), ([31, 43], [55, 59, 62, 69])]
    t = 0; i = 0
    while t < E-1:
        lo, hi = ch[i % 4]; g = min(1, .45+i*.08); L = min(bar+1.6, E-t)
        m.add(Q.pad(hi, L, 700+140*i, 1.5, 1.6), t, .95*g, .8); m.add(Q.pad(lo, L, 300, 1, 1.6), t, .85*g, .3); d.add(Q.boom(3, 60, 30), t, .28*g, .8)
        for j, o in enumerate((0, 2, 1, 3, 2, 1, 3, 0)):
            q = t+j*bar/8
            if q < E-4 and i > 0: m.add(Q.piano(hi[o]+12, 3, .55+.3*(j % 4 == 0)), q, .26, .9, .35*(-1)**j)
        if 4 <= i <= 10: m.add(Q.strings([76, 72, 79, 74][i % 4], L, 2300, 1.0, 1.4), t, .75, 1.0)
        t += bar; i += 1
    d.add(Q.wind(E, 4, 4), 0, .35, .4); d.out(path, m, room=5, lufs=-16)

FILM = dict(shots=shots, score=score, grain=4.5, titles=[
 dict(text='OVERVIEW', at=60, len=90, size=210, wdth=100, wght=200, track=70, y=.24, drift=.03, out=30, **{'in': 28}),
 dict(text='Every human story, one frame', at=N[7]+60, len=90, size=36, wdth=100, wght=500, y=.93, out=24, **{'in': 20})])
