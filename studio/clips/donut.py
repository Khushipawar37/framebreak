"""Donut. Glaze first, then the good part."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    sky([(-1, srgb('#ffd6de')), (1, srgb('#fff3ea'))], .55); cyc(srgb('#ffb3c4'), .55, y=7)
    n, k = 220, 96; R0, r0 = 1.06, .62
    def torus(f):
        v = []
        for i in range(n):
            a = math.tau*i/n
            for j in range(k): b = math.tau*j/k; rr, z = f(a, b); v.append((rr*math.cos(a), rr*math.sin(a), z))
        return v, [(i*k+j, ((i+1) % n)*k+j, ((i+1) % n)*k+(j+1) % k, i*k+(j+1) % k) for i in range(n) for j in range(k)]
    lump = lambda a, b, g=1: 1+.045*noise.noise(Vector((math.cos(a)*1.6*g, math.sin(a)*1.6*g, b*.6)))
    dough = lambda a, b: (R0+r0*math.cos(b)*lump(a, b), .52+r0*.80*math.sin(b)*lump(a, b))
    v, f = torus(dough); d = mat('dough', srgb('#d99a52'), .62, Subsurface_Weight=.35, Subsurface_Scale=.12, Subsurface_Radius=(1, .45, .2)); c = node(d, 'TexCoord'); sp = node(d, 'SeparateXYZ'); wire(d, c.outputs['Object'], sp.inputs[0]); nz = noise_tex(d, 6, 8, .65); ad = node(d, 'Math', operation='MULTIPLY_ADD'); ad.inputs[1].default_value = .22; wire(d, nz, ad.inputs[0]); wire(d, sp.outputs['Z'], ad.inputs[2]); wire(d, ramp(d, ad.outputs[0], [(.22, srgb('#b4692a')), (.46, srgb('#cf8a42')), (.60, srgb('#f6dba6')), (.70, srgb('#f6dba6')), (.86, srgb('#cf8a42'))]), bsdf(d).inputs['Base Color']); bump(d, noise_tex(d, 26, 8, .7), .55, .03); root = link(D.objects.new('root', None)); o = obj('dough', mesh('dough', v, f), d); o.parent = root
    # glaze flows down and stops at its own drips
    drip = lambda a: .15+.42*max(0, noise.noise(Vector((math.cos(a)*3.1, math.sin(a)*3.1, 4))))+.16*noise.noise(Vector((math.cos(a)*7, math.sin(a)*7, 1))); ang = {i: drip(math.tau*i/n) for i in range(n)}
    J = 60; g = mat('glaze', srgb('#ff6f9f'), .10, Subsurface_Weight=.2, Subsurface_Scale=.08, Coat_Weight=1., Coat_Roughness=.03)
    def glaze(p):
        v = []
        for i in range(n):
            a = math.tau*i/n; lo, hi = math.pi/2-(math.pi/2+ang[i]*1.5-.12)*p, math.pi/2+(math.pi/2+.30+.3*ang[(i+31) % n]-.1)*p
            for j in range(J):
                u = j/(J-1); b = lo+(hi-lo)*u; rr, z = dough(a, b); th = .055*(1-abs(2*u-1)**7)*(1+.35*math.exp(-((u-.05)/.05)**2)+.35*math.exp(-((u-.95)/.05)**2))-.012*(u in (0, 1)); cx, cz = R0, .52; dx, dz = rr-cx, z-cz; L = math.hypot(dx, dz) or 1; v.append(((rr+dx/L*th)*math.cos(a), (rr+dx/L*th)*math.sin(a), z+dz/L*th))
        return np.array(v)
    f = [(i*J+j, ((i+1) % n)*J+j, ((i+1) % n)*J+j+1, i*J+j+1) for i in range(n) for j in range(J-1)]; S = [.06, .3, .55, .8, 1.]; go = obj('glaze', mesh('glaze', glaze(S[0]), f), g); go.parent = root; go.shape_key_add(name='Basis'); ks = []
    for q in S[1:]: x = go.shape_key_add(name=str(q)); x.data.foreach_set('co', glaze(q).astype(np.float32).ravel()); ks.append(x)
    for fr in range(-1, N+2):
        p = S[0]+(1-S[0])*ss(.5, 2.7, fr/FPS); i = min(3, max(0, sum(p >= q for q in S)-1)); u = (p-S[i])/(S[i+1]-S[i])
        for q, x in enumerate(ks): x.value = u if q == i else 1-u if q == i-1 else 0; x.keyframe_insert('value', frame=fr)
    rng = np.random.default_rng(6); cols = ['#ffffff', '#ffd23f', '#3bceac', '#4c6fff', '#ff5d3b', '#8e4dff']; me = []
    for h in cols: q = pill('sprinkle', .030, -.095, .095, .029, 16); q.materials.append(mat('sp', srgb(h), .3, Coat_Weight=.6)); me.append(q)
    placed = []
    while len(placed) < 260:
        a, b = rng.uniform(0, math.tau), rng.normal(math.pi/2, .62)
        if not .35 < b < 2.75: continue
        rr, z = dough(a, b); nx, nz_ = math.cos(b), math.sin(b)/.8; L = math.hypot(nx, nz_); nn = Vector((nx/L*math.cos(a), nx/L*math.sin(a), nz_/L)); p = Vector((rr*math.cos(a), rr*math.sin(a), z))+nn*.078
        if any((p-q).length < .115 for q in placed): continue
        placed.append(p); t1 = nn.orthogonal().normalized(); t1.rotate(__import__('mathutils').Quaternion(nn, rng.uniform(0, 6.28))); r1 = t1.to_track_quat('Z', 'Y').to_euler(); T = rng.uniform(2.9, 5.0); sp_ = rng.normal(size=3)*5; o = obj('sp', me[rng.integers(6)]); o.parent = root; h0 = rng.uniform(4.4, 5.4)
        def st(t, p=p, T=T, r1=r1, sp_=sp_, h0=h0): u = t-T; k = max(0, -u); hop = .10*math.exp(-9*u)*abs(math.sin(u*20)) if u > 0 else 0; return dict(loc=(p.x+k*.12*sp_[0]*.2, p.y+k*.12*sp_[1]*.2, p.z+4.9*k*k*1.3+hop), rot=tuple(np.array(r1)+sp_*k), scale=1 if p.z+6.37*k*k < 6 else .001)
        bake(o, st)
    bake(root, lambda t: dict(rot=(.30*ss(5, 7.6, t), 0, .35+t*.22), loc=(0, 0, .55*ss(5, 7.6, t))))
    area((-4.5, -2, 6), (0, 0, .5), 2.6, 420, srgb('#fff3e4')); area((5, 2, 4), (0, 0, .6), 2.4, 240, srgb('#ffd6b0')); area((0, 5, 5), (0, 0, .5), 3, 220, srgb('#ffc0da'))
    move([(0, (-1.3, -5.0, 3.5), (0, 0, .55)), (2.8, (.4, -4.7, 2.9), (0, 0, .62)), (5, (1.1, -5.4, 3.1), (0, 0, .85)), (8, (-.2, -6.2, 3.3), (0, 0, 1.0))], 48, 2.4, lambda t: (0, -.9, .95))

if __name__ == '__main__': run('donut', build)
