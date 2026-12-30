"""Piano. A nocturne with nobody at the keys."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

WHITE = [0, 2, 4, 5, 7, 9, 11]
CH = [(45, 52, 60, 64, 69), (41, 48, 57, 60, 65), (48, 55, 60, 64, 72), (43, 50, 59, 62, 67)]
def notes():
    """(start, length, midi). The score uses the same list, so the picture and the sound agree."""
    out = []; mel = [(0, 76), (.75, 74), (1, 72), (1.5, 71), (2, 72), (2.75, 69), (3, 67), (3.5, 69), (4, 72), (4.75, 74), (5, 76), (5.5, 79), (6, 74), (6.75, 71), (7, 72)]
    for b, c in enumerate(CH):
        for i, q in enumerate((0, 1, 2, 3, 4, 3, 2, 1)): out.append((b*2+i*.25, .5, c[q]))
    return out+[(t, .62, m) for t, m in mel]
def build(s):
    sky([(-1, (.004, .004, .006)), (.2, (.02, .02, .03)), (1, (.03, .035, .05))], .8)
    iv = mat('ivory', srgb('#f6efe0'), .16, Coat_Weight=.5, Subsurface_Weight=.1, Subsurface_Scale=.05); eb = mat('ebony', (.010, .009, .009), .20, Coat_Weight=.4); lq = mat('lacquer', (.004, .004, .005), .05, Coat_Weight=1., Coat_Roughness=.01); felt = mat('felt', srgb('#7a0d18'), .95, Sheen_Weight=.8); brass = mat('brass', srgb('#e0b050'), .18, Metallic=1.)
    ns = notes(); lo, hi = 28, 96
    def down(m):
        hits = [(a, d) for a, d, k in ns if k == m]
        return lambda t: min(1, sum(ss(a-.05, a+.015, t)*(1-ss(a+d-.05, a+d+.12, t)) for a, d in hits)) if hits else 0
    x = 0; X = {}
    for m in range(lo, hi):
        if m % 12 in WHITE: X[m] = x; x += .236
    mid = X[64]
    for m in range(lo, hi):
        d = down(m)
        if m % 12 in WHITE: o = box('w', (.228, 1.52, .22), iv, (0, 0, 0), .014); px, y, z, ang = X[m]-mid, 0, 0, .040
        else: o = box('b', (.118, .96, .20), eb, (0, 0, 0), .022); px, y, z, ang = X[m-1]+.118-mid, .30, .175, .046
        if any(k == m for *_, k in ns): bake(o, lambda t, d=d, px=px, y=y, z=z, ang=ang: dict(loc=(px, y, z-.045*d(t)), rot=(ang*d(t), 0, 0)))
        else: o.location = (px, y, z)
    box('felt', (12, .10, .12), felt, (0, .80, .16), .03); box('fall', (12, .10, 1.5), lq, (0, .92, .85), .03); box('slip', (12, .34, .20), lq, (0, -.95, -.06), .04); box('desk', (12, 1.4, .08), lq, (0, 1.6, 1.62), .03); text('FRAMEBREAK', .20, brass, (0, .866, .62), (math.pi/2, 0, 0), .004)
    # candle
    wax = mat('wax', srgb('#fff0d2'), .4, Subsurface_Weight=.6, Subsurface_Scale=.25); fx, fy = 1.75, 1.35
    obj('dish', lathe('dish', smooth_prof([(0, 1.66), (.26, 1.66), (.34, 1.74), (.36, 1.75), (.27, 1.70), (0, 1.69)]), 64), brass, (fx, fy, 0)); obj('candle', lathe('candle', smooth_prof([(.13, 1.68), (.13, 2.25), (.115, 2.29), (.06, 2.255), (0, 2.25)]), 48), wax, (fx, fy, 0)); fl = obj('flame', lathe('flame', smooth_prof([(0, 0), (.028, .035), (.024, .10), (0, .20)], 8), 20), glow('flame', srgb('#ffb14a'), 55), (fx, fy, 2.28)); l = lamp(srgb('#ffa450'), 170, .05, (fx, fy-.02, 2.42))
    rnd = lambda t: 1+.10*math.sin(t*17)+.07*math.sin(t*29+1); bake(fl, lambda t: dict(scale=(1, 1, rnd(t)), rot=(.05*math.sin(t*5), .06*math.sin(t*7), 0)))
    for f in range(N): l.data.energy = 170*(.9+.1*rnd(f/FPS)); l.data.keyframe_insert('energy', frame=f)
    area((-5, 1.5, 4.5), (0, 0, 0), 2.2, 900, srgb('#8fb4ff')); area((-2, -5, 4), (0, 0, 0), 3, 240, srgb('#ffd8b0'))
    move([(0, (-3.1, -2.7, 1.25), (-.9, .1, .1)), (4, (-.7, -2.9, 1.5), (.25, .1, .15)), (8, (1.5, -3.3, 1.35), (.7, .3, .45))], 46, 1.7, lambda t: (lerp(-.9, .9, t/8), -.3, .1))

if __name__ == '__main__': run('piano', build)
