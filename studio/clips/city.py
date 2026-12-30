"""City. Above the avenue at one in the morning."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    s.cycles.samples = max(28, s.cycles.samples); HZ = srgb('#3a2350')
    sky([(-1, srgb('#1a1230')), (0, srgb('#a34a5a')), (.05, srgb('#5b2c5e')), (.25, srgb('#171a42')), (1, srgb('#0a1038'))], .8)
    rng = np.random.default_rng(21); mats = []
    for k in range(5):   # facades: a window grid where every cell decides for itself whether anyone is up
        m = mat('tower', srgb(['#1b1d2a', '#2a2430', '#15202c', '#2b2a2c', '#1a1a22'][k]), .28, Specular_IOR_Level=.7, Coat_Weight=.3); c = node(m, 'NewGeometry'); g = node(m, 'SeparateXYZ'); wire(m, c.outputs['Position'], g.inputs[0]); oi = node(m, 'ObjectInfo'); nrm = node(m, 'SeparateXYZ'); wire(m, c.outputs['True Normal'], nrm.inputs[0])
        def M(op, a, b=None, c_=None):
            n = node(m, 'Math', operation=op)
            for i, v in enumerate((a, b, c_)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: wire(m, v, n.inputs[i])
            return n.outputs[0]
        ax = M('ABSOLUTE', nrm.outputs['X']); side = M('ADD', M('MULTIPLY', g.outputs['Y'], ax), M('MULTIPLY', g.outputs['X'], M('SUBTRACT', 1, ax))); pw, ph = [(.62, .95), (.45, .80), (.9, .9), (.5, 1.1), (.7, .75)][k]
        u, v = M('DIVIDE', side, pw), M('DIVIDE', g.outputs['Z'], ph); fu, fv = M('FRACT', u), M('FRACT', v); win = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', fu, .16), M('LESS_THAN', fu, .84)), M('MULTIPLY', M('GREATER_THAN', fv, .22), M('LESS_THAN', fv, .82)))
        cb = node(m, 'CombineXYZ'); wire(m, M('FLOOR', u), cb.inputs[0]); wire(m, M('FLOOR', v), cb.inputs[1]); wire(m, M('ADD', M('MULTIPLY', oi.outputs['Random'], 90), M('MULTIPLY', ax, 7)), cb.inputs[2]); wn = node(m, 'TexWhiteNoise'); wire(m, cb.outputs[0], wn.inputs['Vector']); fl = node(m, 'TexWhiteNoise', noise_dimensions='1D'); wire(m, M('ADD', M('FLOOR', v), M('MULTIPLY', oi.outputs['Random'], 50)), fl.inputs['W'])
        lit = M('MULTIPLY', win, M('GREATER_THAN', M('ADD', wn.outputs['Value'], M('MULTIPLY', fl.outputs['Value'], .35)), .86)); up = M('LESS_THAN', M('ABSOLUTE', nrm.outputs['Z']), .5); cc = node(m, 'SeparateColor'); wire(m, wn.outputs['Color'], cc.inputs[0]); wire(m, ramp(m, cc.outputs[1], [(0, srgb('#ffb45e')), (.55, srgb('#ffd59a')), (.8, srgb('#fff1da')), (.95, srgb('#a8d4ff'))]), bsdf(m).inputs['Emission Color']); wire(m, M('MULTIPLY', M('MULTIPLY', lit, up), M('MULTIPLY_ADD', cc.outputs[2], 2.6, .8)), bsdf(m).inputs['Emission Strength']); haze(m, HZ, 30, 420, .75, .93); mats.append(m)
    bx = mesh('b', [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (0, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)], False); bm = []
    for m in mats: q = bx.copy(); q.materials.append(m); bm.append(q)
    red = glow('beacon', srgb('#ff2a1c'), 30); bb = lathe('bb', uvball(.16, 8), 12); bb.materials.append(red)
    for i in range(-13, 14):
        for j in range(-3, 40):
            x, y = i*11.0+(5.5 if i >= 0 else -5.5)*1.0, j*11.5
            if i == 0 or i == -1: x += 1.6*(1 if i == 0 else -1)
            c = math.exp(-((x)/60)**2)*math.exp(-((y-150)/130)**2); h = rng.uniform(5, 12)+rng.random()**2.2*62*c+8*c
            if abs(x) < 14: h = min(h, 13+.10*max(0, y))+rng.uniform(0, 5)
            k = rng.integers(5); w, d = rng.uniform(6.6, 8.6), rng.uniform(6.8, 9); z = 0; n = 1+(h > 24)+(h > 42)
            for q in range(n):
                hh = h*(.62, .26, .12)[q] if n == 3 else h*(.7, .3)[q] if n == 2 else h; o = obj('t', bm[k], None, (x, y, z)); o.scale = (w*(1-.22*q), d*(1-.22*q), hh); z += hh
            if h > 34: a = box('mast', (.12, .12, h*.14), mats[0], (x, y, z+h*.07), 0); o = obj('bb', bb, None, (x, y, z+h*.14)); p = rng.uniform(0, 2); bake(o, lambda t, p=p: dict(scale=.4+1.2*max(0, math.sin((t+p)*3.1))))
    road = mat('road', (.012, .012, .016), .22, Specular_IOR_Level=.7); bump(road, noise_tex(road, 1.2, 6, .6), .15, .02); haze(road, HZ, 40, 420, .8, .9); obj('road', mesh('road', [(-300, -60, 0), (300, -60, 0), (300, 480, 0), (-300, 480, 0)], [(0, 1, 2, 3)]), road)
    cm = {}
    for nm, h, pw in (('w', '#fff0d8', 34), ('r', '#ff2412', 20)): q = lathe('l', uvball(.13, 6), 10); q.materials.append(glow(nm, srgb(h), pw)); cm[nm] = q
    for lane, d in ((-2.6, -1), (-1.2, -1), (1.2, 1), (2.6, 1)):
        for i in range(44):
            y0 = rng.uniform(-40, 430); v = rng.uniform(9, 14); r = link(D.objects.new('car', None))
            for sx in (-.42, .42): obj('l', cm['r' if d > 0 else 'w'], None, (sx, 0, .5)).parent = r
            bake(r, lambda t, y0=y0, v=v, lane=lane, d=d: dict(loc=(lane, y0+d*v*t, 0)))
    st = lathe('s', uvball(.11, 6), 10); st.materials.append(glow('s', srgb('#ffb060'), 40))
    for j in range(-6, 90):
        for sx in (-4.6, 4.6): obj('lamp', st, None, (sx, j*5.2, 3.2))
    move([(0, (-1.5, -26, 17), (0, 60, 15)), (4, (.6, 2, 19), (0, 90, 17)), (8, (2.4, 34, 27), (-2, 140, 22))], 28, None)

if __name__ == '__main__': run('city', build)
