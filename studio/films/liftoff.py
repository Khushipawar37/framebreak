"""LIFTOFF. Artemis II, 1 April 2026. 120 BPM: one beat = 12 frames, one bar = 48."""
S = lambda src, t, frames, **k: dict(src=src, **{'in': t}, frames=frames, **k)
shots = [
 S('anam_3', .4, 96, **{'from': (.42, .5, .84), 'to': (.43, .52, .72)}, look='dusk', fadein=30, tail=14),
 S('anam_62', 6.5, 72, speed=1.6, **{'from': (.52, .5, .84), 'to': (.52, .5, .80)}, look='dusk'),
 S('tl_0', 1.0, 72, speed=[(0, 1.2), (.6, 2.4), (1, 7)], **{'from': (.46, .56, .86), 'to': (.44, .58, .66)}, look='dusk'),
 S('suit_48', .15, 48, speed=.8, **{'from': (.55, .5, .92), 'to': (.58, .5, .80)}, look='cold', ease=True),
 S('engine_4', .4, 36, speed=.8, **{'from': (.5, .42, .74), 'to': (.5, .42, .66)}, look='steel', exp=.8),
 S('anam_20', 11, 36, **{'from': (.52, .5, .62), 'to': (.52, .47, .54)}, look='dusk', exp=.85),
 S('tower_1400', 2, 24, **{'from': (.5, .70, .50), 'to': (.5, .72, .42)}, look='fire', fadeout=8),
 S('engine_4', 6.7, 48, speed=[(0, 1.2), (.35, .9), (1, .45)], **{'from': (.5, .44, .80), 'to': (.5, .46, .62)}, look='fire', shake=9, flash=.5),
 S('broll_1640', 2, 24, **{'from': (.55, .44, .80), 'to': (.55, .46, .70)}, look='steel', shake=12),
 S('broll_1100', 3, 24, **{'from': (.42, .44, .66), 'to': (.40, .46, .56)}, look='steel', shake=12),
 S('osb_28', 3.5, 72, speed=[(0, 3.2), (.5, 2.0), (1, .9)], **{'from': (.5, .56, .74), 'to': (.5, .54, .60)}, look='fire', shake=3),
 S('osb_28', 20, 96, speed=1.0, **{'from': (.5, .56, .58), 'to': (.5, .40, .66)}, look='fire', shake=6, flash=.55),
 S('slolow_30', 17, 48, speed=1.4, **{'from': (.5, .52, .70), 'to': (.5, .46, .64)}, look='fire'),
 S('osb_28', 32.5, 48, speed=1.2, **{'from': (.5, .42, .40), 'to': (.5, .34, .44)}, look='fire', shake=7),
 S('cessna120_34', 14, 96, speed=1.0, **{'from': (.5, .42, .95), 'to': (.5, .42, .84)}, look='fire', shake=2, flash=.35),
 S('cessna120_68', 20, 48, speed=1.3, **{'from': (.5, .38, .74), 'to': (.5, .36, .64)}, look='fire', shake=5),
 S('cessna120_68', 42, 24, speed=2, **{'from': (.55, .42, .70), 'to': (.56, .40, .62)}, look='fire', shake=6),
 S('cessna120_150', 14, 24, speed=2.5, **{'from': (.54, .55, .74), 'to': (.56, .52, .66)}, look='fire', shake=6),
 S('cessna120_150', 38, 72, speed=[(0, 3), (.4, 1), (1, .5)], **{'from': (.42, .56, .86), 'to': (.42, .62, .70)}, look='fire', shake=3),
 S('supercut_174', 3.0, 120, speed=[(0, 1.2), (.3, 2.6), (1, 1.6)], **{'from': (.46, .53, .96), 'to': (.46, .53, .80)}, look='fire', fadeout=16),
 S('earth_90', 1, 144, speed=2.2, **{'from': (.5, .64, .92), 'to': (.5, .72, .84)}, look='orbit', fadein=20, fadeout=36),
]
N = [0]
for s in shots: N.append(N[-1]+s['frames'])

def score(path):
    import score as Q
    T = [n/24 for n in N]; m = Q.Mix(T[-1]); d = Q.Mix(T[-1]); B = .5
    ign, lift, clear, sep, orb = T[7], T[11], T[14], T[19], T[20]
    # dusk: wind over grass, one held chord, a clock that will not stop
    d.add(Q.wind(T[3]+1, 2, 2), 0, .9, .1)
    m.add(Q.pad([38, 45, 50, 57], T[3]+.5, 620, 2.5, 1.2), 0, .8, .5)
    m.add(Q.pad([34, 46, 50, 53, 57], ign-T[3], 800, .8, .1), T[3], .9, .5)
    for t, n in ((1, 74), (2.5, 69), (4, 77), (5.5, 76), (7, 69), (8.5, 74)): m.add(Q.piano(n, 3.5, .8), t, .38, .9, .2*(-1)**n)
    t = 4
    while t < ign-.5: d.add(Q.tick(5200 if round(t*2) % 2 else 3900), t, .10+.16*(t/ign), .3, .3 if round(t*2) % 2 else -.3); t += B
    for q in (3, 4, 5, 6): d.add(Q.boom(1.8, 70, 34), T[q], .34, .3)
    d.add(Q.riser(4.6), ign-4.95, .55, .3); d.add(Q.reverse(Q.boom(1.4)), T[10]-1.4, .3, .2)
    # ignition: a real RS-25 start recording under the synthetic low end
    d.add(Q.sample('aud/engine_a.wav', 10.6, 7.5, .02, 2.5), ign, 2.2, .1)
    d.add(Q.boom(3), ign, 1.0, .35); m.add(Q.braam(26, 3), ign, .8, .4)
    d.add(Q.rumble(sep-ign, .05, 1.0), ign, .55, .05); d.add(Q.crackle(sep-lift+.5, .4, 2.5, 80), lift-.2, .55, .12)
    for q in (8, 9): d.add(Q.taiko(66), T[q], .8, .3)
    # liftoff: the groove arrives with the light
    d.add(Q.boom(3.4, 110, 28), lift, 1.25, .4); m.add(Q.braam(26, 4), lift, 1.0, .45)
    prog = [([26, 38], [50, 57, 62, 65]), ([22, 34], [50, 58, 62, 65]), ([29, 41], [48, 57, 60, 65]), ([24, 36], [48, 55, 60, 64])]
    t = lift; k = 0
    while t < sep-.01:
        bar = int((t-lift)/2+1e-6); lo, hi = prog[bar % 4]
        if k % 16 == 0:
            L = min(2.2, sep-t); m.add(Q.pad(hi, L, 1500+350*bar, .05, .3), t, .95, .4); m.add(Q.pad(lo, L, 420, .03, .2), t, 1.0, .1)
            top = [69, 74, 72, 76][bar % 4]+(12 if t >= clear+4 else 0); m.add(Q.strings(top, L, 3000), t, .75, .6)
        m.add(Q.pulse(lo[1]+(12 if k % 4 == 2 else 0)), t, .42, .15, .35*(-1)**k)
        if k % 4 == 0 and t > lift: d.add(Q.taiko(62), t, .72, .22); m.pump(t, .55, .3)
        if t >= clear and k % 8 in (3, 6): d.add(Q.taiko(98, .5), t, .36, .3, .35)
        if t >= clear and k % 2: d.add(Q.tick(7200, .03), t, .2, .1, -.3)
        t += .125; k += 1
    for q in (14, 15, 18): d.add(Q.boom(2.4), T[q], .75, .3)
    for q in (12, 13, 15, 16, 17, 18): d.add(Q.whoosh(.6), T[q]-.42, .5, .2)
    # separation: everything falls away and only the tone is left
    d.add(Q.riser(1.9), sep-1.9, .5, .3); d.add(Q.boom(4.5, 120, 27), sep, 1.25, .7)
    m.add(Q.pad([38, 50, 57, 62, 66], T[-1]-sep, 900, 1.2, 3), sep, .75, .8)
    for i, n in enumerate((78, 74, 69, 74, 81, 78)): m.add(Q.piano(n, 4, .8), sep+1.0+i*1.25, .42, 1.1, .25*(-1)**i)
    d.out(path, m, env=[(0, -7), (ign-1, -5), (ign-.02, -4), (ign, 0), (sep, 0), (sep+2, -2), (T[-1], -3)])

FILM = dict(shots=shots, score=score, titles=[
 dict(text='LIFTOFF', at=N[14]+2, len=92, size=360, wdth=62, wght=800, track=40, y=.5, drift=.04, out=16, split=(4, 130, 985), **{'in': 2}),
 dict(text='Artemis II, 1 April 2026', at=N[20]+44, len=76, size=34, wdth=100, wght=500, y=.91, out=20, **{'in': 16}),
])
