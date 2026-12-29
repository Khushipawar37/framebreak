"""STAR. Five years of the Sun, as recorded by the Solar Dynamics Observatory. 96 BPM: one beat = 15 frames."""
def S(src, t, frames, a, b=None, **k): return dict(src=src, **{'in': t, 'from': a, 'to': b or a}, frames=frames, look='star', **k)
shots = [
 S('sun5_50', .3, 120, (.5, .5, 1), (.5, .46, .88), speed=.9, fadein=40),
 S('sun5_50', 7.5, 90, (.5, .52, .96), (.52, .54, .80), speed=1.1, tail=15),
 S('sun5_50', 23.6, 60, (.42, .5, .92), (.42, .5, .80), speed=1.6),
 S('sun5_50', 27.4, 60, (.42, .48, .78), (.42, .5, .92), speed=1.8),
 S('sun5_90', .8, 90, (.62, .52, .92), (.64, .56, .74), speed=1.3),
 S('sun5_90', 8.4, 60, (.5, .5, .94), (.42, .46, .70), speed=[(0, 2.6), (1, .6)], fadeout=9),
 S('sun5_135', .4, 120, (.34, .42, .92), (.30, .40, .72), speed=[(0, 1.8), (.4, .9), (1, .6)], flash=.6, shake=3),
 S('sun5_135', 9.5, 60, (.52, .52, .86), (.52, .52, .66), speed=1.8),
 S('sun5_188', 19, 15, (.4, .5, .8), (.4, .5, .72), speed=2), S('sun5_135', 18, 15, (.42, .5, .7), (.42, .5, .62), speed=2),
 S('sun5_188', 47.5, 15, (.4, .42, .8), (.4, .4, .72), speed=2), S('sun5_188', 13, 15, (.55, .6, .8), (.55, .62, .72), speed=2),
 S('sun5_135', 30, 60, (.58, .4, .9), (.60, .36, .72), speed=2, flash=.35),
 S('sun5_90', 38, 60, (.55, .5, .92), (.56, .52, .70), speed=1.7),
 S('sun5_188', 36.2, 60, (.55, .5, .92), (.60, .46, .72), speed=1.7, flash=.3),
 S('sun5_188', 41, 60, (.40, .42, .92), (.40, .46, .74), speed=1.6, shake=3),
 S('sun5_50', 14.9, 90, (.5, .40, .98), (.54, .56, .90), speed=1.0, tail=20),
 S('sun5_188', 65, 120, (.5, .5, .90), (.5, .5, 1), speed=.7, fadeout=60),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    T = [n/24 for n in N]; E = T[-1]; m = Q.Mix(E); d = Q.Mix(E); b = .625; drop, calm = T[6], T[16]
    ch = [([26, 38], [57, 62, 65, 69]), ([29, 41], [57, 60, 65, 72]), ([22, 34], [58, 62, 65, 70]), ([24, 36], [55, 60, 64, 67])]
    d.add(Q.rumble(drop, 5, .2, 110), 0, .45, .3); d.add(Q.crackle(drop, 6, .2, 14), 0, .3, .8)
    t = 0; i = 0
    while t < drop-.1:
        lo, hi = ch[i % 4]; L = min(3.6, drop-t+.1)
        m.add(Q.pad(lo+hi[:1+i], L, 380+160*i, 1.2, .9), t, .85, .6)
        for j in range(4): d.add(Q.boom(1.1, 62, 36), t+j*b, .18+.05*i, .5) if j in (0, 1) and t+j*b < drop-.5 else None
        t += 2.5; i += 1
    d.add(Q.riser(5, 140, 6500), drop-5.05, .7, .3); d.add(Q.reverse(Q.boom(1.6)), drop-1.95, .5, .3)
    d.add(Q.boom(4.5, 130, 26), drop, 1.35, .6); m.add(Q.braam(26, 4.5, 2000), drop, 1.1, .5); d.add(Q.rumble(calm-drop, .05, 1.2, 130), drop, .55, .1)
    t = drop; k = 0
    while t < calm-.02:
        bar = int((t-drop)/2.5+1e-6); lo, hi = ch[bar % 4]
        if k % 16 == 0:
            L = min(2.8, calm-t+.3); m.add(Q.pad(hi, L, 1500+250*bar, .06, .4), t, 1.0, .5); m.add(Q.pad(lo, L, 420, .03, .3), t, 1.05, .1)
            m.add(Q.strings([74, 77, 82, 79][bar % 4], L, 3200, .1, .4), t, .85, .8); m.add(Q.braam(lo[0], 2.4, 1000), t, .45, .4)
        if k % 16 in (0, 6, 8, 11): d.add(Q.taiko(60 if k % 16 in (0, 8) else 84), t, .85 if k % 16 == 0 else .5, .35); m.pump(t, .45)
        if k % 16 == 8: d.add(Q.hp(Q.crackle(.5, .001, .4, 150), 700), t, .7, .6)
        m.add(Q.pulse(hi[(0, 2, 1, 3)[k % 4]]+12, .2, 2400), t, .22, .5, .5*(-1)**k); t += b/4; k += 1
    for q in range(8, 16): d.add(Q.whoosh(.5), T[q]-.36, .45, .2); d.add(Q.boom(1.5), T[q], .5, .2)
    d.add(Q.boom(4, 90, 26), calm, .9, 1); m.add(Q.pad([26, 38, 50, 57, 62, 65], E-calm, 800, .5, 4), calm, .95, .9)
    for i, n in enumerate((81, 77, 74, 77, 69)): m.add(Q.piano(n, 4.5, .8), calm+.6+i*1.25, .42, 1.2, .25*(-1)**i)
    d.out(path, m, room=4, env=[(0, 3), (drop-.4, 2), (drop, 0), (calm, 0), (calm+1.5, -3), (E, -4)])

FILM = dict(shots=shots, score=score, titles=[
 dict(text='STAR', at=N[6]+2, len=112, size=420, wdth=88, wght=100, track=150, y=.5, drift=.06, out=22, **{'in': 2})])
