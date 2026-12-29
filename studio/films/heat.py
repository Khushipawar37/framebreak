"""HEAT. No colour, only temperature. 144 BPM: one beat = 10 frames."""
S = lambda src, t, frames, a, b=None, **k: dict(src=src, **{'in': t, 'from': a, 'to': b or a}, frames=frames, look='mono', **k)
shots = [
 S('engine_4', .4, 60, (.5, .40, .80), (.5, .40, .62), fadein=24, exp=.75),
 S('tower_1400', 1, 40, (.5, .68, .52), (.5, .71, .40)),
 S('engine_4', 3, 20, (.32, .30, .40), (.30, .30, .36), exp=.8), S('engine_4', 4, 20, (.68, .30, .40), (.70, .30, .36), exp=.8),
 S('engine_4', 5.0, 20, (.5, .30, .34), (.5, .34, .28), exp=.75, fadeout=7),
 S('engine_4', 6.8, 40, (.5, .44, .84), (.5, .46, .62), speed=[(0, 1.2), (1, .5)], shake=14, flash=.6),
 S('broll_1640', 2, 20, (.52, .42, .84), (.52, .44, .74), shake=14), S('broll_1100', 3, 10, (.40, .44, .70), shake=14),
 S('broll_1640', 6, 10, (.50, .55, .50), shake=16), S('tower_1400', 12, 20, (.5, .70, .46), (.5, .72, .38), shake=8),
 S('engine_4', 13, 10, (.5, .5, .50), shake=18), S('broll_1100', 8, 10, (.62, .5, .60), shake=14),
 S('supercut_106', .3, 80, (.52, .5, 1.0), (.52, .44, .80), shake=3, flash=.45),
 S('osb_28', 24, 40, (.5, .56, .34), (.5, .48, .38), speed=1.4, shake=7), S('engine_4', 9.2, 20, (.5, .5, .74), (.5, .52, .58), shake=16, exp=.85),
 S('broll_60', 1, 20, (.40, .5, .92), (.36, .5, .84), speed=3), S('osb_28', 34, 20, (.5, .36, .30), (.5, .32, .33), speed=1.6, shake=9),
 S('cessna120_68', 24, 40, (.5, .40, .80), (.5, .38, .66), speed=1.5, shake=6), S('cessna120_150', 22, 20, (.48, .52, .74), (.48, .5, .62), speed=3, shake=6),
 S('supercut_106', 3.0, 20, (.52, .3, .5), (.52, .28, .44), shake=8),
 S('supercut_190', .3, 200, (.44, .5, 1.0), (.42, .5, .84), speed=[(0, 1), (.25, 2.2), (1, 1.2)], flash=.7, fadeout=60),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    T = [n/24 for n in N]; E = T[-1]; m = Q.Mix(E); d = Q.Mix(E); b = 10/24; ign, big, sep = T[5], T[12], T[20]
    d.add(Q.rumble(ign, 2, .3, 90), 0, .4, .2); m.add(Q.pad([28, 40, 47], ign, 420, 2, .05), 0, .7, .4)
    t = 0; k = 0
    while t < ign-b:
        d.add(Q.tick(3000 if k % 4 == 0 else 6000, .04), t, .16+.03*k/4, .25, .4*(-1)**k); t += b/2 if t > T[2] else b; k += 1
    for q in (1, 2, 3, 4): d.add(Q.boom(1.6, 80, 32), T[q], .6, .4)
    d.add(Q.riser(ign), 0, .55, .3)
    d.add(Q.sample('aud/engine_a.wav', 10.6, sep-ign, .02, .1), ign, 4.5, .15); d.add(Q.rumble(sep-ign, .03, .1), ign, .5)
    t = ign; k = 0; bass = [28, 28, 31, 26]
    while t < sep-.02:
        n = bass[int((t-ign)/(4*b)+1e-6) % 4]
        if k % 4 == 0: d.add(Q.boom(.7, 150, 40), t, .95, .08); m.pump(t, .75, .28)
        if k % 8 == 4: d.add(Q.taiko(120, .5), t, .8, .4); d.add(Q.hp(Q.crackle(.3, .001, .25, 160), 900), t, .8, .4)
        d.add(Q.tick(8200, .03), t, .32 if k % 4 == 2 else .16, .08, .3*(-1)**k)
        m.add(Q.pulse(n+12*(k % 4 == 3), .13, 900+2600*(k/ (32*4)) ), t, 1.5, .12); t += b/4; k += 1
    for q in (5, 12): d.add(Q.boom(3, 120, 28), T[q], 1.1, .4); m.add(Q.braam(28, 3.2, 2200), T[q], 1.0, .4)
    for q in (6, 9, 13, 14, 15, 16, 17, 18, 19): m.add(Q.braam(28 if q % 2 else 34, .5, 1500), T[q], .5, .25); d.add(Q.whoosh(.35), T[q]-.27, .4, .1)
    d.add(Q.riser(2.2, 300, 8000), sep-2.2, .65, .3)
    d.add(Q.boom(5, 130, 25), sep, 1.4, .9); m.add(Q.braam(16+12, 5, 900), sep, .8, .8)
    m.add(Q.pad([28, 40, 47, 52, 59, 66], E-sep, 800, .8, 3.4), sep, .8, .9)
    d.out(path, m, env=[(0, -7), (ign-.02, -4), (ign, 0), (sep, 0), (sep+2.5, -3), (E, -4)], lufs=-13)

FILM = dict(shots=shots, score=score, grain=11, titles=[
 dict(text='HEAT', at=N[12]+1, len=58, size=320, wdth=125, wght=900, track=12, y=.45, drift=.03, split=(2, 205, 980), out=6, **{'in': 1})])
