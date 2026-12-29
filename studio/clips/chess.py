"""Chess. The queen crosses the board and the black king falls."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
from mathutils import Quaternion

BASE = [(0, 0), (.36, 0), (.38, .05), (.36, .11), (.30, .15), (.31, .19), (.27, .23)]
def body(neck, h): return [(.20, .34), (neck+.03, h*.62), (neck, h*.86), (neck+.10, h*.90), (neck+.11, h*.93), (neck+.03, h*.97)]
PROF = dict(
    pawn=BASE+body(.10, .78)+[(.10, .80), (.17, .88), (.19, .97), (.15, 1.07), (0, 1.12)],
    rook=BASE+body(.15, .90)+[(.17, .92), (.24, .97), (.25, 1.15), (.19, 1.15), (.18, 1.06), (0, 1.06)],
    bishop=BASE+body(.10, 1.05)+[(.10, 1.07), (.18, 1.18), (.17, 1.32), (.07, 1.48), (.05, 1.51), (.06, 1.55), (0, 1.60)],
    queen=BASE+body(.11, 1.30)+[(.12, 1.32), (.18, 1.45), (.25, 1.68), (.20, 1.67), (.12, 1.70), (.06, 1.76), (.07, 1.82), (0, 1.87)],
    king=BASE+body(.12, 1.42)+[(.13, 1.44), (.19, 1.58), (.24, 1.80), (.20, 1.84), (.09, 1.90), (.05, 1.93), (0, 1.94)])

def build(s):
    sky([(-1, (.01, .008, .006)), (.1, (.05, .035, .025)), (1, (.02, .025, .035))], .7)
    iv = mat('ivory', srgb('#efdcb8'), .22, Subsurface_Weight=.25, Subsurface_Scale=.06, Coat_Weight=.5, Coat_Roughness=.1); eb = mat('ebony', srgb('#1b1210'), .2, Coat_Weight=.7, Coat_Roughness=.08)
    for m in (iv, eb): h = noise_tex(m, 14, 6, .6, (1, 1, .15)); bump(m, h, .05, .01)
    def marble(name, a, b, k):
        m = mat(name, a, .09, Coat_Weight=.3); h = noise_tex(m, 1.3, 12, .62, (1, 1, 1), 1.8); wire(m, ramp(m, h, [(.40, a), (.485, b), (.51, b), (.60, a)]), bsdf(m).inputs['Base Color']); return m
    A, B = marble('light', srgb('#e8e0d2'), srgb('#a8987f'), 0), marble('dark', srgb('#22150f'), srgb('#5c4030'), 1)
    for i in range(8):
        for j in range(8): box('sq', (.996, .996, .2), B if (i+j) % 2 == 0 else A, (i-3.5, j-3.5, -.1), .006, 2)
    W = wood('walnut', srgb('#1c0d06'), srgb('#5a2f17'), 1.2)
    for x, y, a, b in ((0, 4.35, 9.4, .7), (0, -4.35, 9.4, .7), (4.35, 0, .7, 8), (-4.35, 0, .7, 8)): box('rim', (a, b, .34), W, (x, y, -.11), .05)
    obj('table', mesh('t', [(-40, -40, -.3), (40, -40, -.3), (40, 40, -.3), (-40, 40, -.3)], [(0, 1, 2, 3)]), wood('table', srgb('#0d0604'), srgb('#2a140a'), .5, .3))
    me = {}
    def piece(kind, col, f, r):
        key = (kind, col)
        if key not in me: me[key] = lathe(kind, smooth_prof(PROF[kind]), 72); me[key].materials.append(iv if col == 'w' else eb)
        o = obj(kind, me[key], None, (f-3.5, r-3.5, 0))
        if kind == 'king':
            for sz in ((.05, .05, .22), (.16, .05, .05)): c = box('cross', sz, iv if col == 'w' else eb, (0, 0, 2.02), .012); c.parent = o
        if kind == 'queen':
            for q in range(9): a = q*math.tau/9; c = obj('bead', lathe('bead', [(.035*math.sin(math.pi*i/10) if 0 < i < 10 else 0, -.035*math.cos(math.pi*i/10)) for i in range(11)], 16), iv if col == 'w' else eb, (.225*math.cos(a), .225*math.sin(a), 1.69)); c.parent = o
        return o
    for k, c, f, r in [('king', 'w', 6, 0), ('rook', 'w', 5, 0), ('pawn', 'w', 5, 1), ('pawn', 'w', 6, 1), ('pawn', 'w', 7, 2), ('pawn', 'w', 4, 3), ('bishop', 'w', 2, 3), ('pawn', 'w', 0, 1), ('pawn', 'w', 1, 2), ('rook', 'b', 5, 7), ('pawn', 'b', 5, 6), ('pawn', 'b', 7, 6), ('pawn', 'b', 6, 5), ('bishop', 'b', 3, 6), ('rook', 'b', 0, 7), ('pawn', 'b', 0, 6), ('pawn', 'b', 1, 5), ('queen', 'b', 2, 6)]: piece(k, c, f, r)
    q = piece('queen', 'w', 3, 2); a, b = np.array((-.5, -1.5)), np.array((2.5, 2.5+1))
    b = np.array((3.5-1, 2.5))
    def slide(t): u = ss(1.3, 2.9, t); p = a+(b-a)*u; return dict(loc=(p[0], p[1], .16*math.sin(math.pi*u)**.6 if 0 < u < 1 else 0))
    bake(q, slide)
    k = piece('king', 'b', 6, 7); d = np.array((.988, .152, 0)); foot = np.array((2.5, 3.5, 0))+d*.37; piv = link(D.objects.new('pivot', None)); k.parent = piv; k.location = tuple(-d*.37)
    def fall(t):
        u = max(0, t-4.6); th = 1.40*min(1, u/1.1)**2.6 if u < 1.1 else 1.40-.15*abs(math.sin((u-1.1)*8))*math.exp(-(u-1.1)*3.6)
        return dict(loc=foot, rot=Quaternion((-d[1], d[0], 0), th).to_euler())
    bake(piv, fall)
    area((-6, 5, 7), (1, 1, 0), 2.6, 1500, srgb('#ffdcb0')); area((7, 6, 4), (2, 2, .5), 1.6, 420, srgb('#a9c8ff')); area((-3, -7, 5), (1, 1, .5), 4, 420, srgb('#ffe8d0'))
    def foc(t): u = ss(1.3, 2.9, t); p = a+(b-a)*u; v = ss(3.4, 4.4, t); return (lerp(p[0], 2.7, v), lerp(p[1], 3.5, v), 1.2-.7*ss(4.9, 5.6, t))
    move([(0, (-3.6, -4.2, 1.6), (-.2, -.6, 1.0)), (1.6, (-1.6, -4.0, 1.8), (.6, .2, .9)), (3.1, (2.6, -2.9, 2.3), (2.3, 2.2, .9)), (4.6, (6.0, .3, 2.5), (2.8, 3.1, .8)), (8, (6.9, 3.1, 2.2), (2.9, 3.4, .4))], 44, 1.1, foc)

if __name__ == '__main__': run('chess', build)
