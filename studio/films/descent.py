"""How a model learns. Height is how wrong it is; learning is rolling downhill.

The path is worked out by gradient descent with momentum on this exact landscape, not drawn by hand.
"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
import kit, stage
SEC = 18; H = 5.0; RB = .17
_r = np.random.default_rng(11); HILL = [(-3.2, 2.6, 1.5, .50), (.4, 3.7, 1.3, .36), (3.4, 1.9, 1.5, .52), (-.9, .9, .85, .20), (1.9, -.6, .8, .24), (-3.6, -.9, 1.3, .36), (4.2, -2.6, 1.3, .42), (-1.6, -3.9, 1.4, .34)]; PIT = [(1.0, -2.2, 1.45, .62), (-1.9, -1.3, .75, .18), (.7, 1.3, .8, .14)]
def height(x, y):
    z = .30+.017*(x*x+y*y)
    for a, b, s, h in HILL: z = z+h*np.exp(-((x-a)**2+(y-b)**2)/(2*s*s))
    for a, b, s, h in PIT: z = z-h*np.exp(-((x-a)**2+(y-b)**2)/(2*s*s))
    return z
def Zh(x, y): return (height(x, y)-FLOOR)*2.6
_X, _Y = np.meshgrid(np.linspace(-5, 5, 400), np.linspace(-5, 5, 400)); FLOOR = 0.; FLOOR = float(height(_X, _Y).min())
def grad(p): e = 1e-3; return np.array((Zh(p[0]+e, p[1])-Zh(p[0]-e, p[1]), Zh(p[0], p[1]+e)-Zh(p[0], p[1]-e)))/(2*e)
def path(start, lr=.0105, mu=.90, n=420):
    p = np.array(start, float); v = np.zeros(2); out = [p.copy()]
    for _ in range(n): v = mu*v-lr*grad(p); p = p+v; out.append(p.copy())
    return np.array(out)
START = (-1.55, 3.35); PATH = path(START); T0, T1 = 5.0, 14.0
def step(t): return float(np.interp(t, (T0, T0+3.4, T1), (0, 46, 260))) if t > T0 else 0.
def on(t):
    k = step(t); i = min(int(k), len(PATH)-2); q = lerp(PATH[i], PATH[i+1], k-i); return q
def rest(q, r=RB): g = grad(q); n = np.array((-g[0], -g[1], 1.)); n /= np.linalg.norm(n); return np.array((q[0], q[1], Zh(*q)))+n*r

def build(s):
    stage.length(SEC); s.cycles.samples = int(os.environ.get('SPP', 12)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    sky([(-1, srgb('#f3cdb4')), (0, srgb('#ffd9bf')), (.25, srgb('#f7a98f')), (1, srgb('#8f6fae'))], .75)
    m = mat('land', (1, 1, 1), .42, Coat_Weight=.25, Coat_Roughness=.2); c = node(m, 'TexCoord'); sp = node(m, 'SeparateXYZ'); wire(m, c.outputs['Object'], sp.inputs[0]); mr = node(m, 'MapRange'); top = float(Zh(_X, _Y).max()); mr.inputs['From Max'].default_value = 3.0; wire(m, sp.outputs['Z'], mr.inputs['Value'])
    col = ramp(m, mr.outputs[0], [(0, srgb('#0b3b4f')), (.12, srgb('#12707a')), (.3, srgb('#3fb59a')), (.5, srgb('#ffd98f')), (.72, srgb('#ff7f50')), (1, srgb('#c22f5c'))])
    # contour lines, like a map
    f = node(m, 'Math', operation='MULTIPLY'); f.inputs[1].default_value = 7.; wire(m, sp.outputs['Z'], f.inputs[0]); fr = node(m, 'Math', operation='PINGPONG'); fr.inputs[1].default_value = .5; wire(m, f.outputs[0], fr.inputs[0]); ln = ramp(m, fr.outputs[0], [(0, (1,)*3), (.035, (1,)*3), (.06, (0,)*3)]); mx = node(m, 'MixRGB'); wire(m, ln, mx.inputs[0]); wire(m, col, mx.inputs[1]); mx.inputs[2].default_value = (1, .95, .86, 1); wire(m, mx.outputs[0], bsdf(m).inputs['Base Color'])
    grid('land', -H, H, -H, H, 420, 420, Zh, m)
    side = mat('side', srgb('#0a2f40'), .5); n = 200; t = np.linspace(-H, H, n)
    for ax, sg in ((0, -1), (0, 1), (1, -1), (1, 1)):
        q = np.full(n, sg*H); x, y = (q, t) if ax == 0 else (t, q); z = Zh(x, y); v = [(a, b, c_) for a, b, c_ in zip(x, y, z)]+[(a, b, -.7) for a, b in zip(x, y)]; obj('side', mesh('side', v, [(i, i+1, n+i+1, n+i) for i in range(n-1)], False), side)
    obj('table', mesh('table', [(-90, -90, -.7), (90, -90, -.7), (90, 90, -.7), (-90, 90, -.7)], [(0, 1, 2, 3)]), mat('table', srgb('#f6c3a6'), .5))
    # the model: a steel ball that really rolls
    bm = mat('ball', (.95, .95, .97), .08, Metallic=1.); b = obj('ball', lathe('b', uvball(RB), 64), bm); dn = noise_tex(bm, 9, 2, .5, coord='Object'); rough_var(bm, dn, .04, .22); b.rotation_mode = 'QUATERNION'; from mathutils import Quaternion; rot = Quaternion(); prev = None
    for fr_ in range(-1, stage.N+2):
        t = fr_/30; q = on(t); p = rest(q); drop = 1-min(1, max(0, (t-1.6)/.75))**2; bounce = .28*abs(math.sin((t-2.35)*7.2))*math.exp(-(t-2.35)*3.2) if t > 2.35 else 0; p = p+np.array((0, 0, 7*drop if t < 2.35 else bounce))
        if prev is not None:
            d = p-prev; L = math.hypot(d[0], d[1])
            if L > 1e-6 and t > T0: rot = Quaternion((-d[1]/L, d[0]/L, 0), L/RB) @ rot
        prev = p; b.location = p; b.rotation_quaternion = rot; b.keyframe_insert('location', frame=fr_); b.keyframe_insert('rotation_quaternion', frame=fr_)
    # its trail, and a flag of light at the bottom
    cu = D.curves.new('trail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .026; cu.bevel_resolution = 3; k = np.linspace(0, 260, 1400); pts = np.array([rest(np.array((np.interp(i, range(len(PATH)), PATH[:, 0]), np.interp(i, range(len(PATH)), PATH[:, 1]))), .02) for i in k]); sp_ = cu.splines.new('POLY'); sp_.points.add(len(k)-1); sp_.points.foreach_set('co', np.c_[pts, np.ones(len(k))].astype(np.float32).ravel()); cu.materials.append(glow('trail', srgb('#ffffff'), 1.6)); link(D.objects.new('trail', cu)); cu.bevel_factor_mapping_end = 'SPLINE'
    seg = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))))
    for fr_ in range(-1, stage.N+2): cu.bevel_factor_end = float(np.interp(step(fr_/30), k, seg/seg[-1])); cu.keyframe_insert('bevel_factor_end', frame=fr_)
    # ghost arrows: every way it could step, steepest one lit
    p0 = np.array(START); g = -grad(p0); a0 = math.atan2(g[1], g[0])
    for i in range(12):
        a = a0+i*math.pi/6; hit = i == 0; am = glow('arrow', srgb('#ffffff' if hit else '#5b1c3a'), 3 if hit else .25); L = .95 if hit else .62; d = np.array((math.cos(a), math.sin(a))); P_ = [rest(p0+d*(.30+L*u), .035) for u in np.linspace(0, 1, 12)]; cc = D.curves.new('ar', 'CURVE'); cc.dimensions = '3D'; cc.bevel_depth = .02 if hit else .012; cc.bevel_resolution = 2; q = cc.splines.new('POLY'); q.points.add(11); q.points.foreach_set('co', np.c_[np.array(P_), np.ones(12)].astype(np.float32).ravel()); cc.materials.append(am); link(D.objects.new('ar', cc)); cone = obj('tip', lathe('tip', [(0, .13), (.055, 0), (0, 0)], 20), am, P_[-1]); cone.rotation_euler = Vector(P_[-1]-P_[-2]).to_track_quat('Z', 'Y').to_euler(); on_ = 3.0+i*.035 if not hit else 3.7
        for fr_ in range(80, 175):
            t = fr_/30; e = ss(on_, on_+.35, t)*(1-ss(T0+.05, T0+.3, t)); cc.bevel_factor_end = e; cc.keyframe_insert('bevel_factor_end', frame=fr_); cone.scale = (max(1e-4, ss(on_+.25, on_+.45, t)*(1-ss(T0, T0+.2, t))),)*3; cone.keyframe_insert('scale', frame=fr_)
    sun((-.62, .55, -.62), 3.4, srgb('#ffe3c4'), .035); area((7, -8, 7), (0, 0, 0), 6, 260, srgb('#9fb4ff'))
    sm = lambda t: np.mean([rest(on(t+d)) for d in np.linspace(-.7, .7, 15)], 0)
    keys = []
    for t, off, foc in ((0, (6.6, -11.8, 7.4), None), (2.2, (4.2, -7.0, 4.6), None), (3.4, (2.5, -3.3, 2.4), 1), (5.0, (2.3, -3.1, 2.2), 1), (6.2, (2.6, -3.0, 1.9), 1), (7.4, (3.1, -2.7, 1.8), 1), (8.6, (2.9, -2.6, 2.7), 1), (10, (2.3, -2.5, 3.5), 1), (12, (1.8, -2.4, 3.7), 1), (14, (3.0, -4.6, 5.0), 1), (16, (6.4, -11.0, 8.2), None), (18, (6.0, -11.6, 8.6), None)):
        c_ = sm(max(t, 2.4)); aim = c_+np.array((-.25, 0, -.55 if t < 5.5 else .1)) if foc else (np.array((-.3, 0, .3)) if t != 2.2 else lerp(c_, np.array((0, 0, .5)), .3)); keys.append((t, tuple((c_ if foc else np.zeros(3))+np.array(off)), tuple(aim)))
    move(keys, 42, 4., lambda t: rest(on(t)))

def track(): json.dump([round(float(Zh(*on(i/30))/Zh(*START)*2.27+.04), 4) for i in range(SEC*30)], open(f'{WORK}/descent.json', 'w'))
if __name__ == '__main__':
    if sys.argv[1:2] == ['track']: track(); print('start', Zh(*START), 'end', Zh(*PATH[260]), PATH[260], 'low', _X.flat[height(_X, _Y).argmin()], _Y.flat[height(_X, _Y).argmin()])
    else: run('descent', build)
