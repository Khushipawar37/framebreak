"""Balloons. Dawn over the mountains, and nobody is in a hurry."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

HAZE = srgb('#ffc7a0')
def land(X, Y): r = fbm(X, Y, 95, 8, .5, 6, True)**2.0; return 74*r*np.clip((Y-20)/170, .12, 1)*(.5+.8*fbm(X, Y, 210, 2, .5, 3))-28
def build(s):
    sky([(-1, srgb('#d99a86')), (0, srgb('#ffc79a')), (.07, srgb('#ffb08a')), (.22, srgb('#d79ab4')), (.5, srgb('#7f9ace')), (1, srgb('#3a62a8'))], .85)
    m = mat('land', srgb('#3c4a35'), .95); wire(m, ramp(m, noise_tex(m, .12, 8, .6), [(.35, srgb('#2c3a2c')), (.55, srgb('#5c5a3e')), (.7, srgb('#8a7358'))]), bsdf(m).inputs['Base Color']); bump(m, noise_tex(m, .8, 9, .7), .9, .8); haze(m, HAZE, 25, 560, .85, .97); grid('land', -420, 420, -20, 640, 700, 560, land, m)
    f = mat('fog', (1, 1, 1), 1); nt = f.node_tree; out = nt.nodes['Material Output']; tr = node(f, 'BsdfTransparent'); em = node(f, 'Emission'); em.inputs[0].default_value = (*srgb('#ffd8bd'), 1); mx = node(f, 'MixShader'); nz = noise_tex(f, .022, 6, .55, (1, 2.2, 1), .4)
    wire(f, ramp(f, nz, [(.36, (0, 0, 0)), (.62, (.62,)*3)]), mx.inputs[0]); wire(f, tr.outputs[0], mx.inputs[1]); wire(f, em.outputs[0], mx.inputs[2]); wire(f, mx.outputs[0], out.inputs['Surface'])
    for z in (-19, -16.5, -14, -11.5): o = obj('fog', mesh('f', [(-400, 10, z), (400, 10, z), (400, 640, z), (-400, 640, z)], [(0, 1, 2, 3)]), f); bake(o, lambda t, z=z: dict(loc=(t*(.5+.12*z), 0, 0)))
    s.cycles.transparent_max_bounces = 16
    pal = [('#e23b2e', '#ffd34d', '#fff1d8'), ('#1e5aa8', '#ffffff', '#ff7f3f'), ('#f28c28', '#7a1f5c', '#ffe3a8'), ('#14746f', '#f4d58d', '#e4572e'), ('#8d2b8b', '#ffb3c6', '#ffe5b4'), ('#d62246', '#ffffff', '#1d3557')]
    prof = smooth_prof([(.62, 0), (1.05, .75), (1.75, 1.75), (2.45, 2.95), (2.75, 4.1), (2.45, 5.3), (1.65, 6.15), (.7, 6.55), (0, 6.62)], 7); S = 144; bodies = []
    for c in pal:
        me = lathe('envelope', prof, S); co = np.array([v.co[:] for v in me.vertices]); a = np.arctan2(co[:, 1], co[:, 0]); g = 1+.030*np.abs(np.sin(a*12)); co[:, 0] *= g; co[:, 1] *= g; me.vertices.foreach_set('co', co.ravel()); me.update()
        for h in c: q = mat('cloth', srgb(h), .55, Sheen_Weight=.3, Subsurface_Weight=.12, Subsurface_Scale=.3); haze(q, HAZE, 25, 420, .7, .92); me.materials.append(q)
        me.polygons.foreach_set('material_index', [(1 if 2.9 < sum(me.vertices[i].co.z for i in p.vertices)/len(p.vertices) < 4.6 and ((k % S)//6) % 2 else 2 if ((k % S)//6) % 4 == 0 else 0) for k, p in enumerate(me.polygons)]); bodies.append(me)
    wick = mat('wicker', srgb('#6b4022'), .8); bump(wick, noise_tex(wick, 14, 2, .5, (1, 1, 5)), .8, .03); rope = mat('rope', srgb('#2a1a12'), .8); fire = glow('fire', srgb('#ffb45a'), 40)
    rng = np.random.default_rng(4); P = [(-4.6, 22, 2.2, 0), (6.8, 31, 5.0, 1), (-.5, 46, .2, 2), (14, 58, 10.5, 3), (-17, 52, 9.5, 4), (5, 84, 14, 5), (-9, 96, 3, 1), (27, 98, 2, 0), (-34, 104, 15, 3), (16, 135, 19, 2), (-20, 150, 11, 5), (42, 150, 13, 4), (-55, 170, 7, 0), (2, 190, 9, 3), (30, 210, 25, 1), (-38, 230, 24, 2)]
    for i, (x, y, z, k) in enumerate(P):
        r = link(D.objects.new('balloon', None)); obj('env', bodies[k]).parent = r; box('basket', (.80, .80, .62), wick, (0, 0, -1.55), .06).parent = r; box('lip', (.88, .88, .08), rope, (0, 0, -1.23), .03).parent = r
        for sx in (-1, 1):
            for sy in (-1, 1): e = obj('rope', pill('rope', .016, 0, 1.32, .005, 8), rope, (sx*.38, sy*.38, -1.25)); e.rotation_euler = (-sy*.06, sx*.06, 0); e.parent = r
        fl = obj('flame', lathe('flame', smooth_prof([(0, 0), (.10, .12), (.08, .45), (0, .85)]), 16), fire, (0, 0, -.55)); fl.parent = r; ph = rng.uniform(0, 5); v = rng.uniform(.22, .42)
        bake(fl, lambda t, ph=ph: dict(scale=max(.001, (ss(.0, .15, (t+ph) % 5)-ss(1.1, 1.3, (t+ph) % 5))*(1+.12*math.sin(t*47)))))
        bake(r, lambda t, x=x, y=y, z=z, ph=ph, v=v: dict(loc=(x+.22*t, y, z+v*t), rot=(.02*math.sin(t*.7+ph), .02*math.sin(t*.6+ph), ph+t*.05)))
    sun((.72, .42, -.24), 4.4, srgb('#ffc48c'), .02)
    move([(0, (-3, -7, 3.2), (.5, 40, 6.2)), (8, (2.2, -1.5, 5.8), (1.5, 40, 7.6))], 34, 4, lambda t: (0, 26, 4))

if __name__ == '__main__': run('balloons', build)
