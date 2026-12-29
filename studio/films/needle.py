"""NEEDLE. The X-59, built to break the sound barrier quietly. 120 BPM: one beat = 12 frames."""
def S(src, t, frames, a, b=None, **k): return dict(src=src, **{'in': t, 'from': a, 'to': b or a}, frames=frames, look='air', **k)
shots = [
 S('x59a_8', .2, 96, (.5, .55, .98), (.5, .56, .74), speed=1.2, fadein=30),
 S('x59b_48', 6.6, 48, (.42, .42, .88), (.42, .40, .78), speed=.8), S('x59b_48', 9.9, 48, (.48, .46, .92), (.48, .44, .78), speed=1.3),
 S('x59b_82', 2.2, 48, (.40, .48, .74), (.44, .48, .66), speed=1.3),
 S('x59b_64', 3, 24, (.42, .5, .90), (.42, .5, .82)), S('x59b_82', 9.6, 24, (.48, .44, .60), (.48, .44, .54)),
 S('x59b_98', 15, 60, (.56, .52, .80), (.60, .52, .60), speed=[(0, 1), (1, 4)], shake=4),
 S('x59b_145', 27.9, 36, (.72, .52, .66), (.74, .50, .60), speed=1.1, shake=3),
 S('x59a_122', 16.5, 96, (.48, .46, .96), (.48, .46, .82), speed=1.2, flash=.4),
 S('x59a_152', 1, 48, (.46, .48, .86), (.44, .46, .72), speed=1.5), S('x59a_152', 17, 48, (.55, .48, .84), (.60, .48, .70), speed=1.4),
 S('x59a_212', 1.2, 48, (.5, .52, .84), (.5, .56, .66), speed=1.5, shake=2),
 S('x59a_122', 9, 24, (.42, .42, .6), (.40, .42, .54), speed=2), S('x59a_182', 22, 24, (.62, .44, .6), (.64, .42, .54), speed=2),
 S('x59a_298', 5, 72, (.52, .48, .90), (.50, .48, .66), speed=[(0, 2.4), (1, .7)], flash=.25),
 S('x59a_270', 7.6, 96, (.50, .46, .82), (.50, .46, .62), speed=1.2),
 S('x59a_386', .3, 120, (.52, .5, 1), (.52, .5, .84), speed=[(0, .9), (1, 1.2)]),
 S('x59a_328', 4.6, 120, (.5, .5, .92), (.5, .48, .74), speed=.6, fadeout=48),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    T = [n/24 for n in N]; E = T[-1]; m = Q.Mix(E); d = Q.Mix(E); up, glide, land = T[8], T[15], T[17]
    ch = [([33, 45], [57, 60, 64, 71]), ([29, 41], [57, 60, 65, 69]), ([24, 36], [55, 60, 64, 71]), ([31, 43], [55, 59, 62, 69])]
    d.add(Q.wind(4.5, 1.5, 1.5), 0, .8, .1); d.add(Q.hp(Q.rumble(up, 6, .1, 700), 200), 0, .28, .1)
    t = 0; k = 0
    while t < glide-.01:
        bar = int(t/2+1e-6); lo, hi = ch[bar % 4]; hot = t >= up-.01; z = min(1, t/up)
        if k % 16 == 0:
            L = min(2.3, glide-t+.2); m.add(Q.pad(hi, L, 1900 if hot else 400+700*z, .1, .4), t, 1.0 if hot else .6, .5); m.add(Q.pad(lo, L, 400, .05, .2), t, .9 if hot else .45, .1)
            if hot: m.add(Q.strings([76, 77, 79, 74][bar % 4], L, 3400, .06, .3), t, .7, .7)
        if t >= 2:
            m.add(Q.pulse(lo[1]+(0, 0, 12, 0, 7, 0, 12, 0)[k % 8], .14, 700+2600*z), t, .5, .1, .25*(-1)**k)
            m.add(Q.pulse(hi[(0, 1, 2, 3, 2, 1)[k % 6]]+12, .22, 2800), t, .10+.14*z, .5, .6*(-1)**k)
        if hot or (T[3] <= t < up-.5):
            if k % 4 == 0: d.add(Q.boom(.6, 150, 44), t, .9 if hot else .5, .05); m.pump(t, .7, .3)
            if k % 8 == 4 and hot: d.add(Q.hp(Q.crackle(.3, .001, .25, 180), 1000), t, .9, .5); d.add(Q.taiko(170, .3), t, .45, .3)
            if k % 4 == 2: d.add(Q.tick(8600, .06), t, .4, .1)
        t += .125; k += 1
    d.add(Q.riser(4, 200, 8000), up-4, .7, .3); d.add(Q.boom(3.6, 130, 28), up, 1.2, .5); m.add(Q.braam(33, 3, 2400), up, .7, .4)
    for q in (1, 2, 3): d.add(Q.boom(1.6, 80, 34), T[q], .5, .4)
    for q in (4, 5, 6, 7, 9, 10, 11, 12, 13, 14): d.add(Q.whoosh(.45), T[q]-.32, .5, .2)
    d.add(Q.boom(4, 100, 27), glide, .9, .9); d.add(Q.wind(E-glide, .5, 3), glide, 1.1, .1)
    for i in range(3): m.add(Q.pad(sum(ch[i], []), 4.6, 1100, .8, 1.2), glide+i*4.5, .8, .8) if glide+i*4.5 < E-2 else None
    for i, n in enumerate((83, 76, 79, 72, 74, 76, 69, 71, 64)): m.add(Q.piano(n, 4, .8), glide+.5+i*1.25, .38, 1.1, .3*(-1)**i) if glide+.5+i*1.25 < E-3 else None
    d.out(path, m, env=[(0, -6), (up-.4, -2), (up, 0), (glide, 0), (glide+1, -4), (E, -4)])

FILM = dict(shots=shots, score=score, titles=[
 dict(text='NEEDLE', at=N[8]+2, len=88, size=170, wdth=125, wght=800, track=150, y=.82, drift=.04, out=14, **{'in': 2})])
