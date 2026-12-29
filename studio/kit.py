"""Shared pieces for the stand-alone clips: textured materials, gradient skies, free camera moves."""
from stage import *

def node(m, kind, **k):
    n = m.node_tree.nodes.new('ShaderNode'+kind)
    for a, v in k.items():
        if hasattr(n, a): setattr(n, a, v)
        else: n.inputs[a.replace('_', ' ')].default_value = v
    return n
def wire(m, a, b): m.node_tree.links.new(a, b)
def bsdf(m): return m.node_tree.nodes['Principled BSDF']
def ramp(m, fac, stops):
    r = node(m, 'ValToRGB'); e = r.color_ramp.elements; wire(m, fac, r.inputs[0])
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
    return r.outputs[0]
def noise_tex(m, scale, detail=5, rough=.55, stretch=(1, 1, 1), distort=0, coord='Object'):
    c = node(m, 'TexCoord'); mp = node(m, 'Mapping'); mp.inputs['Scale'].default_value = stretch; n = node(m, 'TexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=distort)
    wire(m, c.outputs[coord], mp.inputs[0]); wire(m, mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
def bump(m, height, strength=.2, dist=.02):
    b = node(m, 'Bump', Strength=strength, Distance=dist); wire(m, height, b.inputs['Height']); wire(m, b.outputs[0], bsdf(m).inputs['Normal']); return b
def rough_var(m, height, lo, hi): wire(m, ramp(m, height, [(.3, (lo,)*3), (.7, (hi,)*3)]), bsdf(m).inputs['Roughness'])
def glow(name, color, power): return mat(name, color, .5, Emission_Color=(*color, 1), Emission_Strength=power)
def wood(name, dark, light, scale=2.2, rough=.35, axis=(1, 9, 9)):
    m = mat(name, light, rough, Coat_Weight=.35, Coat_Roughness=.12); h = noise_tex(m, scale, 9, .62, axis, .6); wire(m, ramp(m, h, [(.32, dark), (.52, light), (.72, tuple(a*.6+b*.4 for a, b in zip(light, dark)))]), bsdf(m).inputs['Base Color']); bump(m, h, .12, .01); return m

def sky(stops, strength=1.):
    """Vertical gradient world: stops are (height from -1 to 1, colour)."""
    w = D.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[1].default_value = strength
    c = node(w, 'TexCoord'); s = node(w, 'SeparateXYZ'); r = node(w, 'MapRange'); r.inputs['From Min'].default_value = -1
    wire(w, c.outputs['Generated'], s.inputs[0]); wire(w, s.outputs['Z'], r.inputs['Value']); wire(w, ramp(w, r.outputs[0], [((h+1)/2, c_) for h, c_ in stops]), bg.inputs[0]); return w
def move(keys, lens=50, fstop=None, focus=None, wob=0.):
    f = focus if callable(focus) or focus is None else (lambda t: focus)
    return camera(keys, f or (lambda t: (0, 0, 0)), lens, fstop, f, wob=wob, dive=False)
def box(name, size, m, loc=(0, 0, 0), bev=.02, seg=3):
    x, y, z = (a/2 for a in size); o = obj(name, mesh(name, [(i*x, j*y, k*z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], False), m, loc)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg
    return o
def text(s, size, m, loc=(0, 0, 0), rot=(0, 0, 0), extrude=.004, font='ArchivoBlack'):
    c = D.curves.new(s, 'FONT'); c.body = s; c.size = size; c.extrude = extrude; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = D.fonts.load(f'{WORK}/{font}.ttf'); c.materials.append(m); o = link(D.objects.new(s, c)); o.location = loc; o.rotation_euler = rot; return o
def smooth_prof(p, k=6):
    """Round a coarse lathe profile with a Catmull-Rom pass."""
    p = [np.array(a, float) for a in p]; out = []
    for i in range(len(p)-1):
        a, b, c, d = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]
        for u in np.linspace(0, 1, k, endpoint=False): q = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3); out.append((max(0, q[0]), q[1]))
    return out+[tuple(p[-1])]
def haze(m, color, near, far, power=1., cap=1.):
    """Air: the further away a surface is, the more it takes the colour of the sky."""
    out = m.node_tree.nodes['Material Output']; src = out.inputs['Surface'].links[0].from_socket; c = node(m, 'CameraData'); r = node(m, 'MapRange'); r.inputs['From Min'].default_value = near; r.inputs['From Max'].default_value = far; r.inputs['To Max'].default_value = cap
    p = node(m, 'Math', operation='POWER'); p.inputs[1].default_value = power; e = node(m, 'Emission'); e.inputs[0].default_value = (*color, 1); x = node(m, 'MixShader')
    wire(m, c.outputs['View Distance'], r.inputs['Value']); wire(m, r.outputs[0], p.inputs[0]); wire(m, p.outputs[0], x.inputs[0]); wire(m, src, x.inputs[1]); wire(m, e.outputs[0], x.inputs[2]); wire(m, x.outputs[0], out.inputs['Surface']); return m
def grid(name, x0, x1, y0, y1, nx, ny, fn, m):
    """A height field: fn takes arrays and returns z."""
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = fn(X, Y); v = np.stack((X, Y, Z), -1).reshape(-1, 3); i = np.arange(nx*ny).reshape(ny, nx); f = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4)
    me = D.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return obj(name, me, m)
def fbm(X, Y, scale, octaves=6, gain=.5, seed=0, ridged=False):
    """Vectorised value noise."""
    r = np.random.default_rng(seed); T = r.random((256, 256)); out = np.zeros_like(X, dtype=float); a = 1.; tot = 0
    for o in range(octaves):
        x, y = X/scale*2**o+17.3*o, Y/scale*2**o+9.1*o; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10)
        g = lambda p, q: T[(j+q) % 256, (i+p) % 256]; n = (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v)+(g(0, 1)*(1-u)+g(1, 1)*u)*v
        out += a*((1-np.abs(2*n-1)) if ridged else n); tot += a; a *= gain
    return out/tot
def uvball(r, n=32, seg=48): return [(r*math.sin(math.pi*i/n) if 0 < i < n else 0, -r*math.cos(math.pi*i/n)) for i in range(n+1)]
def hair(name, count, k, m):
    h = D.hair_curves.new(name); h.add_curves([k]*count); h.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in h.attributes else None; h.materials.append(m); link(D.objects.new(name, h)); return h
def set_hair(h, P, R): h.position_data.foreach_set('vector', P.astype(np.float32).ravel()); h.attributes['radius'].data.foreach_set('value', R.astype(np.float32).ravel()); h.update_tag()
def lamp(color, energy, size, loc): l = D.lights.new('p', 'POINT'); l.energy = energy; l.color = color; l.shadow_soft_size = size; o = link(D.objects.new('p', l)); o.location = loc; return o
def sun(direction, energy, color, angle=.01): l = D.lights.new('sun', 'SUN'); l.energy = energy; l.color = color; l.angle = angle; o = link(D.objects.new('sun', l)); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); return o
