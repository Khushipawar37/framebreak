"""Lotus. A whole morning of opening, in eight seconds."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

U, V = 26, 15; G = []
def petal(op, L, W, cup, curl, shut):
    """Vertices of one petal, standing at the origin and leaning out by angle op."""
    u = np.linspace(0, 1, U); th = (op*(.25+.75*u**.7)+curl*(u**3))*(1-shut)+(.66-1.42*u)*shut; dz, dx = np.cos(th), np.sin(th); x = np.concatenate(([0], np.cumsum((dx[1:]+dx[:-1])/2)))*L/(U-1); z = np.concatenate(([0], np.cumsum((dz[1:]+dz[:-1])/2)))*L/(U-1)
    w = W*np.sin(np.pi*np.clip(u, 0, 1)**.78)**.72*(1-.12*u)+.05*(1-u); v = np.linspace(-1, 1, V); Y = w[:, None]*v[None]; c = cup*(v[None]**2)*w[:, None]*(1.1-.5*u[:, None]); ridge = .018*np.exp(-(v/.12)**2)[None]*np.sin(np.pi*u)[:, None]
    return np.stack((x[:, None]-(c-ridge)*np.cos(th)[:, None]*1., Y*(1-.16*cup*v[None]**2), z[:, None]+(c-ridge)*np.sin(th)[:, None]), -1)
def update(t):
    for me, a, r0, L, W, k, z0, j in G:
        o = ss(.5+.55*(4-k), 4.2+.75*(4-k), t+j*.25); op = lerp(.10+.02*k, (.42, .72, 1.0, 1.24, 1.46)[k]+j*.06, o)+.012*math.sin(t*1.3+a*3); P = petal(op, L, W, lerp(.85, .46, o), .22+.05*j, 1-o); x = P[..., 0]+r0; c, s = math.cos(a), math.sin(a)
        me.vertices.foreach_set('co', np.stack((x*c-P[..., 1]*s, x*s+P[..., 1]*c, P[..., 2]+z0-.10), -1).astype(np.float32).ravel()); me.update()
def build(s):
    s.render.use_motion_blur = False
    sky([(-1, srgb('#04100f')), (0, srgb('#6f9088')), (.14, srgb('#b9b79c')), (.4, srgb('#6d9196')), (1, srgb('#16323c'))], .5)
    m = mat('petal', srgb('#ffc0d6'), .42, Subsurface_Weight=.45, Subsurface_Scale=.22, Subsurface_Radius=(1, .35, .45), Sheen_Weight=.25); at = node(m, 'Attribute', attribute_name='uvp'); sp = node(m, 'SeparateXYZ'); wire(m, at.outputs['Vector'], sp.inputs[0]); wire(m, ramp(m, sp.outputs['X'], [(0, srgb('#fff3c8')), (.22, srgb('#fff0ee')), (.55, srgb('#ffc3d6')), (.86, srgb('#f0709f')), (1, srgb('#d63f7e'))]), bsdf(m).inputs['Base Color']); wv = node(m, 'TexNoise', Scale=1., Detail=3.); mp = node(m, 'Mapping'); mp.inputs['Scale'].default_value = (1.5, 34, 1); wire(m, at.outputs['Vector'], mp.inputs[0]); wire(m, mp.outputs[0], wv.inputs['Vector']); bump(m, wv.outputs[0], .22, .02)
    f = [(i*V+j, i*V+j+1, (i+1)*V+j+1, (i+1)*V+j) for i in range(U-1) for j in range(V-1)]; rng = np.random.default_rng(3); uv = np.stack(np.meshgrid(np.linspace(0, 1, U), np.linspace(0, 1, V), [0], indexing='ij'), -1).reshape(-1, 3)
    for k, (n, L, W, r0) in enumerate([(6, .92, .27, .16), (8, 1.18, .34, .20), (9, 1.40, .40, .24), (10, 1.55, .44, .27), (9, 1.58, .46, .30)]):
        for i in range(n):
            me = mesh('petal', np.zeros((U*V, 3)), f); me.attributes.new('uvp', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', uv.astype(np.float32).ravel()); o = obj('petal', me, m); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; o.modifiers.new('ss', 'SUBSURF').render_levels = 1; j = rng.uniform(-1, 1); G.append((me, math.tau*(i+.5*(k % 2))/n+rng.normal()*.05+k*.21, r0, L*(1+.05*j), W, k, .22-.035*k, j))
    y = mat('heart', srgb('#e8c53a'), .5, Subsurface_Weight=.2, Subsurface_Scale=.05); obj('pod', lathe('pod', smooth_prof([(0, .1), (.10, .12), (.20, .36), (.235, .50), (.21, .54), (0, .53)]), 48), y)
    for i in range(16): a = i*2.4; r = .175*math.sqrt((i+.5)/16); obj('seed', lathe('seed', uvball(.020, 8), 12), mat('seed', srgb('#7d8a2a'), .5), (r*math.cos(a), r*math.sin(a), .545))
    st = pill('stamen', .008, 0, .34, .007, 8); st.materials.append(mat('st', srgb('#ffd95a'), .5))
    for i in range(120): a = i*2.39996; r = .20+.07*rng.random(); o = obj('st', st, None, (r*math.cos(a), r*math.sin(a), .22)); tl = rng.uniform(.10, .34); bake(o, lambda t, a=a, tl=tl: dict(rot=(-math.sin(a)*tl*ss(2.6, 5.6, t), math.cos(a)*tl*ss(2.6, 5.6, t), 0)))
    w = mat('water', (.003, .012, .012), .03, IOR=1.33, Specular_IOR_Level=.8); n4 = node(w, 'TexNoise', noise_dimensions='4D', Scale=.9, Detail=3.); c = node(w, 'TexCoord'); wire(w, c.outputs['Object'], n4.inputs['Vector'])
    for fr in (-1, N+1): n4.inputs['W'].default_value = fr/FPS*.22; n4.inputs['W'].keyframe_insert('default_value', frame=fr)
    bump(w, n4.outputs[0], .10, .10); obj('water', mesh('w', [(-60, -20, -.02), (60, -20, -.02), (60, 90, -.02), (-60, 90, -.02)], [(0, 1, 2, 3)]), w)
    lf = mat('pad', srgb('#2f6b3a'), .5, Coat_Weight=.12, Subsurface_Weight=.1, Subsurface_Scale=.05); c = node(lf, 'TexCoord'); g = node(lf, 'TexGradient', gradient_type='RADIAL'); wire(lf, c.outputs['Object'], g.inputs[0]); mu = node(lf, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = math.tau*17; wire(lf, g.outputs[1], mu.inputs[0]); sn = node(lf, 'Math', operation='COSINE'); wire(lf, mu.outputs[0], sn.inputs[0]); wire(lf, ramp(lf, sn.outputs[0], [(.0, srgb('#2c6a3c')), (.90, srgb('#2f7040')), (1, srgb('#8fb56a'))]), bsdf(lf).inputs['Base Color']); bump(lf, noise_tex(lf, 4, 5), .25, .04)
    dew = mat('dew', (1, 1, 1), 0, Transmission_Weight=1., IOR=1.33); dm = lathe('dew', [(math.cos(a) if i < 9 else 0, .75*math.sin(a)) for i, a in enumerate(np.linspace(0, math.pi/2, 10))], 24); dm.materials.append(dew)
    for x, y_, r in ((-1.9, -.5, 1.15), (2.0, .5, 1.35), (.9, -2.0, .85), (-2.9, 2.3, 1.6), (3.9, 3.2, 1.6), (.3, 4.2, 1.5), (-5.2, 5.4, 1.8), (6.4, 6.6, 1.9), (-1.2, 8, 1.6)):
        vs = [(0, 0, .01)]; K = 90; A0 = rng.uniform(0, 6.28); R_ = 14
        for q in range(1, R_+1):
            for i in range(K+1): a = A0+.16+(math.tau-.32)*i/K; rr = r*q/R_; vs.append((rr*math.cos(a), rr*math.sin(a), .012+.10*r*(q/R_)**7*(1+.6*math.sin(a*7))+.01*math.sin(a*5)*q/R_))
        fs = [(0, 1+i, 2+i) for i in range(K)]+[(1+(q-1)*(K+1)+i, 1+q*(K+1)+i, 2+q*(K+1)+i, 2+(q-1)*(K+1)+i) for q in range(1, R_) for i in range(K)]; o = obj('pad', mesh('pad', vs, fs), lf, (x, y_, 0)); p = rng.uniform(0, 6); bake(o, lambda t, x=x, y_=y_, p=p: dict(loc=(x, y_, .006*math.sin(t+p)), rot=(.008*math.sin(t*.9+p), .008*math.cos(t*.8+p), 0)))
        for _ in range(int(9*r)): a, rr, q = rng.uniform(0, 6.28), r*.8*math.sqrt(rng.random()), rng.uniform(.015, .055); d = obj('dew', dm, None, (rr*math.cos(a), rr*math.sin(a), .013)); d.scale = (q,)*3; d.parent = o
    area((-4, 3.5, 4.5), (0, 0, .7), 2.4, 330, srgb('#ffd9a8')); area((4, -3.5, 4), (0, 0, .6), 3, 190, srgb('#cfe6ff')); area((3, 5, 2), (0, 0, .8), 1.5, 220, srgb('#ffb0a0'))
    move([(0, (-1.5, -4.6, 1.25), (0, 0, .75)), (4, (.4, -4.4, 1.8), (0, 0, .68)), (8, (1.8, -3.9, 2.9), (0, 0, .5))], 48, 1.6, lambda t: (0, -.35, .7))

if __name__ == '__main__': run('lotus', build, update)
