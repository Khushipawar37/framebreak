"""Saturn. Down through the rings, where the bands turn out to be ice."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    world((0, 0, 0), 1); w = s.world; bg = w.node_tree.nodes['Background']; c = node(w, 'TexCoord'); vo = node(w, 'TexVoronoi', Scale=260.); wire(w, c.outputs['Generated'], vo.inputs['Vector']); st = ramp(w, vo.outputs['Distance'], [(0, (1, 1, 1)), (.055, (0, 0, 0))]); nn = node(w, 'TexNoise', Scale=5.); wire(w, c.outputs['Generated'], nn.inputs['Vector']); mm = node(w, 'MixRGB', blend_type='MULTIPLY'); mm.inputs[0].default_value = 1; wire(w, st, mm.inputs[1]); wire(w, ramp(w, nn.outputs[0], [(.45, (0, 0, 0)), (.7, (1, 1, 1))]), mm.inputs[2]); wire(w, mm.outputs[0], bg.inputs[0])
    C = np.array((-9, 46, 5.)); RP = 17
    p = mat('planet', (1, 1, 1), .85); c = node(p, 'TexCoord'); sp = node(p, 'SeparateXYZ'); wire(p, c.outputs['Object'], sp.inputs[0]); nz = node(p, 'TexNoise', Scale=.35, Detail=6.); mp = node(p, 'Mapping'); mp.inputs['Scale'].default_value = (.5, .5, 3); wire(p, c.outputs['Object'], mp.inputs[0]); wire(p, mp.outputs[0], nz.inputs['Vector'])
    ad = node(p, 'Math', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = 1.2; wire(p, nz.outputs[0], ad.inputs[0]); wire(p, sp.outputs['Z'], ad.inputs[2]); mr = node(p, 'MapRange'); mr.inputs['From Min'].default_value = -RP; mr.inputs['From Max'].default_value = RP; wire(p, ad.outputs[0], mr.inputs['Value'])
    rg = np.random.default_rng(2); cols = ['#c9a873', '#e8cf9e', '#d9b67f', '#f2dfb6', '#c79a62', '#ead2a2', '#b98d5c', '#f0dcb2', '#d6b27b', '#e6cb98', '#a98254', '#dcc08d', '#8f7a5e']; wire(p, ramp(p, mr.outputs[0], [((i+.5+rg.uniform(-.3, .3))/13, srgb(h)) for i, h in enumerate(cols)]), bsdf(p).inputs['Base Color'])
    tilt = (.42, .16, 0); root = link(D.objects.new('root', None)); root.location = C; root.rotation_euler = tilt
    b = obj('planet', lathe('planet', [(RP*math.sin(math.pi*i/96) if 0 < i < 96 else 0, -.92*RP*math.cos(math.pi*i/96)) for i in range(97)], 192), p); b.parent = root; bake(b, lambda t: dict(rot=(0, 0, t*.03)))
    r = mat('rings', srgb('#d8c4a0'), .9); c = node(r, 'TexCoord'); L = node(r, 'VectorMath', operation='LENGTH'); wire(r, c.outputs['Object'], L.inputs[0]); q = node(r, 'TexNoise', noise_dimensions='1D', Scale=.9, Detail=9., Roughness=.72); wire(r, L.outputs['Value'], q.inputs['W']); wire(r, ramp(r, q.outputs[0], [(.3, srgb('#8a7458')), (.5, srgb('#d9c29a')), (.7, srgb('#f5e8cc'))]), bsdf(r).inputs['Base Color'])
    m2 = node(r, 'MapRange'); m2.inputs['From Min'].default_value = 21; m2.inputs['From Max'].default_value = 58; wire(r, L.outputs['Value'], m2.inputs['Value']); e = ramp(r, m2.outputs[0], [(0, (.12,)*3), (.12, (.3,)*3), (.2, (.95,)*3), (.52, (.92,)*3), (.545, (.03,)*3), (.585, (.03,)*3), (.61, (.75,)*3), (.93, (.62,)*3), (1, (0,)*3)]); mx = node(r, 'Math', operation='MULTIPLY'); wire(r, e, mx.inputs[0]); wire(r, ramp(r, q.outputs[0], [(.3, (.25,)*3), (.55, (1,)*3)]), mx.inputs[1]); wire(r, mx.outputs[0], bsdf(r).inputs['Alpha'])
    ri = obj('rings', lathe('rings', [(21, 0), (58, 0)], 256), r); ri.parent = root
    # chunks near the camera, lying in the ring plane
    import mathutils; R_ = mathutils.Euler(tilt).to_matrix(); ice = mat('ice', srgb('#e9dfcd'), .55, Subsurface_Weight=.2, Subsurface_Scale=.05); h = noise_tex(ice, 5, 10, .7); bump(ice, h, 1, .18); rocks = []
    for k in range(7):
        ico = lathe('rock', [(math.sin(math.pi*i/28) if 0 < i < 28 else 0, -math.cos(math.pi*i/28)) for i in range(29)], 40)
        for v in ico.vertices: d = Vector(v.co); v.co = d*(.85+.32*noise.fractal(d*1.1+Vector((k*7, 0, 0)), 1., 2., 5)); v.co.x *= 1+.5*(k % 3)/2
        ico.materials.append(ice); rocks.append(ico)
    cam0 = np.array((6, -2, 3.0)); inv = R_.inverted(); base = np.array(inv @ Vector(np.array((6, 6, 0))-C)); rng = np.random.default_rng(9); n = 0
    while n < 2600:
        q_ = np.array((base[0]+rng.normal()*17, base[1]+rng.uniform(-13, 26), rng.normal()*.32)); rr = math.hypot(q_[0], q_[1])
        if not 25 < rr < 57: continue
        sz = .035*rng.pareto(1.7)+.03; sz = min(sz, .40); x = np.array(R_ @ Vector(q_))+C; sp_ = rng.normal(size=3)*.25; r0 = rng.uniform(0, 6, 3); o = obj('rock', rocks[n % 7], None); o.location = x; o.scale = (sz,)*3; n += 1
        if sz > .09: o['w'] = 1; bake(o, lambda t, x=x, sp_=sp_, r0=r0: dict(rot=tuple(r0+sp_*t)))
        else: o.rotation_euler = r0
    su = D.lights.new('sun', 'SUN'); su.energy = 5.2; su.angle = .006; su.color = srgb('#fff4e2'); o = link(D.objects.new('sun', su)); o.rotation_euler = Vector((.86, .55, -.42)).to_track_quat('-Z', 'Y').to_euler()
    def plane(x, y): v = np.array(R_ @ Vector((0, 0, 1))); return C[2]-((x-C[0])*v[0]+(y-C[1])*v[1])/v[2]
    pts = [(0, 10, -16, 6.5), (3, 7.5, -8, 2.6), (5.5, 5, -2, .75), (8, 2.5, 4, .42)]
    move([(t, (x, y, plane(x, y)+h), (lerp(-6, -10, t/8), 40, lerp(5, 7.5, t/8))) for t, x, y, h in pts], 30, None)

if __name__ == '__main__': run('saturn', build)
