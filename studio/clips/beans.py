"""Beans. Dark roast, dropped by the handful."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    sky([(-1, srgb('#1a0e08')), (.1, srgb('#6b4028')), (1, srgb('#2a1a12'))], .6); cyc(srgb('#8a4a26'), .5, y=9)
    rng = np.random.default_rng(2); bm = []
    for k in range(4):
        n, sg = 40, 56; v = []; f = []
        for i in range(n+1):
            for j in range(sg):
                th = math.pi*i/n; ph = math.tau*j/sg; x, y, z = math.cos(th), math.sin(th)*math.cos(ph), math.sin(th)*math.sin(ph); x *= .30*(1+.05*(k-1.5)); y *= .205; z = z*.15 if z > 0 else z*.085
                g = math.exp(-((y-.018*math.sin(x*11+k))/.020)**2)*(z < 0)*max(0, 1-(x/.285)**8); z += .060*g; q = 1+.035*noise.noise(Vector((x*7+k*5, y*7, z*7))); v.append((x*q, y*q, z*q))
        f = [(i*sg+j, i*sg+(j+1) % sg, (i+1)*sg+(j+1) % sg, (i+1)*sg+j) for i in range(n) for j in range(sg)]
        m = mat('bean', srgb(['#4a2413', '#3a1a0d', '#55290f', '#43200f'][k]), .34, Coat_Weight=.45, Coat_Roughness=.22); nt = noise_tex(m, 9, 9, .7); wire(m, ramp(m, nt, [(.3, srgb('#22100a')), (.65, srgb('#5c2e16'))]), bsdf(m).inputs['Base Color']); bump(m, noise_tex(m, 22, 8, .7, (1, 2, 1)), .30, .012); me = mesh('bean', v, f); me.materials.append(m); bm.append(me)
    cer = mat('ceramic', srgb('#f3ece2'), .16, Coat_Weight=.8, Coat_Roughness=.04); prof = smooth_prof([(0, 0), (.62, 0), (.70, .05), (.72, .12), (1.05, .36), (1.38, .85), (1.50, 1.42), (1.52, 1.50), (1.46, 1.52), (1.42, 1.42), (1.28, .88), (.95, .46), (.5, .26), (0, .22)], 6); cup = obj('cup', lathe('cup', prof, 96), cer); c = D.curves.new('h', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .11; c.bevel_resolution = 8; sp = c.splines.new('BEZIER'); sp.bezier_points.add(3)
    for b, p in zip(sp.bezier_points, ((1.40, 0, 1.20), (2.0, 0, 1.22), (1.98, 0, .62), (1.20, 0, .52))): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    c.materials.append(cer); link(D.objects.new('handle', c)).rotation_euler = (0, 0, .5); fl = obj('floor', mesh('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)]), wood('table', srgb('#2a1208'), srgb('#7a4422'), .7, .32, (7, .7, 7)))
    bpy.ops.rigidbody.world_add(); rw = s.rigidbody_world; col = D.collections.new('rb'); s.collection.children.link(col); rw.collection = col; rw.substeps_per_frame = 6; rw.solver_iterations = 12; rw.point_cache.frame_start = 0; rw.point_cache.frame_end = N+1; rw.time_scale = .52
    def rb(o, kind, shape, **k):
        col.objects.link(o); r = o.rigid_body; r.type = kind; r.collision_shape = shape; r.friction = .55; r.restitution = .22; r.use_margin = True; r.collision_margin = .004
        for a, b in k.items(): setattr(r, a, b)
    rb(cup, 'PASSIVE', 'MESH'); rb(fl, 'PASSIVE', 'BOX')
    n = 260; hv = [(.30*math.cos(p), .205*math.sin(p)*math.cos(q), (.15 if math.sin(q) > 0 else .085)*math.sin(p)*math.sin(q)) for p in (0, .6, 1.2, 1.9, 2.5, math.pi) for q in np.arange(8)*math.tau/8]; hull = mesh('hull', hv, [(i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j) for i in range(5) for j in range(8)])
    for i in range(n): r = .75*math.sqrt(rng.random()); a = rng.uniform(0, 6.28); o = obj('proxy', hull, None, (r*math.cos(a), r*math.sin(a), 2.6+i*.065)); o.rotation_euler = rng.uniform(0, 6.28, 3); o.hide_render = True; obj('bean', bm[i % 4]).parent = o; rb(o, 'ACTIVE', 'CONVEX_HULL', mass=.02, linear_damping=.02, angular_damping=.08)
    area((-4, -3.5, 5.5), (0, 0, .9), 2.0, 460, srgb('#ffe2c0')); area((4.5, 3, 3.5), (0, 0, 1), 1.6, 420, srgb('#ffb070')); area((-3, 5, 3), (0, 0, 1), 2, 260, srgb('#ffd8b4'))
    move([(0, (-1.6, -5.2, 2.3), (0, 0, 1.25)), (4, (.5, -4.7, 2.7), (0, 0, 1.35)), (8, (1.9, -5.0, 3.1), (0, 0, 1.15))], 46, 2.2, lambda t: (0, -.7, 1.5))
    for f in range(N+1): s.frame_set(f)

if __name__ == '__main__': run('beans', build)
