"""Jelly. Five slow lights, a long way down."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

G = []
def prof(k):
    """Bell outline: k = 0 relaxed, 1 squeezed."""
    a = np.linspace(0, 1, 40); r = np.sin(a*1.75)*(1-.30*k*a**2)+.02; z = 1.0*np.cos(a*1.62)*(1+.24*k)-.10*np.sin(a*3)*k; r[0] = 0
    return np.array(list(zip(r, z))+list(zip((r*.90)[::-1], (z*.88-.02)[::-1])))
SEG = 72
def beat(t, p): u = (t*.55+p) % 1; return math.exp(-((u-.22)/.13)**2)+.35*math.exp(-((u-.42)/.16)**2)
def place(t, j):
    lift = sum(.5 for _ in ()) ; u = t*.55+j['p']; h = .62*(u-.16*math.sin(math.tau*u)/1.)*j['s']; x, y, z = j['loc']; return np.array((x+.18*math.sin(t*.4+j['p']*7)+j['dx']*t, y+.1*math.sin(t*.3+j['p']*3), z+h-.62*j['p']*j['s']))
def update(t):
    for j in G:
        k = beat(t, j['p']); P = prof(k); th = np.arange(SEG)*math.tau/SEG; c = place(t, j); s = j['s']; tl = np.array((j['lean'], .12, 1.)); tl /= np.linalg.norm(tl); X = np.cross((0, 1, 0), tl); X /= np.linalg.norm(X); Y = np.cross(tl, X); M = np.stack((X, Y, tl), 1)
        fr = 1+.045*np.cos(th*8)[None]*(np.minimum(np.arange(80), 79-np.arange(80))/39.)[:, None]**2; r = P[:, 0][:, None]*fr; V = np.stack((r*np.cos(th), r*np.sin(th), np.repeat(P[:, 1][:, None], SEG, 1)-.05*np.cos(th*8)[None]*(np.minimum(np.arange(80), 79-np.arange(80))/39.)[:, None]**4), -1).reshape(-1, 3)
        j['me'].vertices.foreach_set('co', ((V@M.T)*s+c).astype(np.float32).ravel()); j['me'].update()
        n, K = j['n'], 26; q = np.linspace(0, 1, K)[None, :, None]; a = j['a']; rim = np.stack((np.cos(a)*P[38, 0], np.sin(a)*P[38, 0], np.full(n, P[38, 1])), -1); rim[j['arm']] *= (.30, .30, 1); rim[j['arm'], 2] += .25
        L = j['len'][:, None]; Q = rim[:, None]*np.array((1, 1, 1.))*(1-.25*q)+0; Q[..., 2] = rim[:, 2][:, None]-L*q[..., 0]
        w = q[..., 0]; ph = t*1.5-w*5.5+j['ph'][:, None]; amp = .20*w**1.1+.05*k*w; Q[..., 0] += amp*np.sin(ph)+.25*w*np.sin(t*.35-w*2+j['p']*5); Q[..., 1] += amp*np.cos(ph*.8+1); Q[..., 2] += .22*k*w*(1-w)
        rad = (np.where(j['arm'], .026, .0045)[:, None]*(1-.75*w)*(1+.6*np.where(j['arm'], 1, 0)[:, None]*np.sin(w*42+j['ph'][:, None])))*s; set_hair(j['h'], (Q@M.T)*s+c, np.maximum(rad, .0008))
def build(s):
    s.render.use_motion_blur = False; s.cycles.transparent_max_bounces = 24; s.cycles.samples = max(28, s.cycles.samples)
    sky([(-1, srgb('#01030a')), (-.2, srgb('#021024')), (.3, srgb('#04304f')), (.8, srgb('#1a7f9c')), (1, srgb('#49b7c4'))], .55)
    rng = np.random.default_rng(8)
    for i, (loc, sc, c, c2, dx) in enumerate([((-.2, 0, -.55), 1.0, '#ff5fa8', '#ffd0a0', .03), ((2.7, 2.4, -1.6), .8, '#7f6bff', '#8fe8ff', -.05), ((-3.1, 3.0, .2), .85, '#38c8ff', '#d0fff0', .06), ((1.7, 6.5, 1.3), .9, '#ff8a5f', '#ffe0a0', -.04), ((-1.9, 8, -2.6), 1.0, '#b45fff', '#ffc0f0', .02)]):
        g = mat('bell', srgb(c), .2); nt = g.node_tree; out = nt.nodes['Material Output']; lw = node(g, 'LayerWeight'); lw.inputs[0].default_value = .35; tr = node(g, 'BsdfTransparent'); em = node(g, 'Emission'); wire(g, ramp(g, lw.outputs['Facing'], [(0, srgb(c)), (.75, srgb(c2)), (1, (1, 1, 1))]), em.inputs[0]); em.inputs[1].default_value = 1.7; a = ramp(g, lw.outputs['Facing'], [(0, (.10,)*3), (.55, (.20,)*3), (1, (.85,)*3)]); sp = noise_tex(g, 7, 3, .5); mu = node(g, 'Math', operation='MULTIPLY_ADD'); wire(g, a, mu.inputs[0]); wire(g, ramp(g, sp, [(.4, (.7,)*3), (.7, (1.5,)*3)]), mu.inputs[1]); mu.inputs[2].default_value = 0
        x = node(g, 'MixShader'); wire(g, mu.outputs[0], x.inputs[0]); wire(g, tr.outputs[0], x.inputs[1]); wire(g, em.outputs[0], x.inputs[2]); gl = node(g, 'BsdfGlossy', Roughness=.12); y = node(g, 'MixShader'); y.inputs[0].default_value = .07; wire(g, x.outputs[0], y.inputs[1]); wire(g, gl.outputs[0], y.inputs[2]); wire(g, y.outputs[0], out.inputs['Surface'])
        me = lathe('bell', [(max(1e-3, r) if q not in (0, 79) else 1e-3, z) for q, (r, z) in enumerate(prof(0))], SEG); obj('bell', me, g); hm = mat('tent', srgb(c2), .5, Emission_Color=(*srgb(c), 1), Emission_Strength=1.1, Alpha=.5); n = 74; h = hair('tentacles', n, 26, hm); arm = np.arange(n) < 9
        G.append(dict(loc=loc, s=sc, p=i*.37 % 1, dx=dx, lean=.22*(-1)**i, me=me, h=h, n=n, arm=arm, a=np.where(arm, np.arange(n)*math.tau/9, rng.uniform(0, math.tau, n)), len=np.where(arm, rng.uniform(1.6, 2.4, n), rng.uniform(1.8, 4.2, n)), ph=rng.uniform(0, 6.28, n))); lamp(srgb(c), 26*sc, .3, (loc[0], loc[1], loc[2]+.4))
    sn = lathe('snow', uvball(1, 6), 8); sn.materials.append(glow('snow', srgb('#bfefff'), .9))
    for i in range(420): p = np.array((rng.uniform(-6, 6), rng.uniform(-4, 9), rng.uniform(-4, 4.5))); v = rng.normal(size=3)*.05; o = obj('snow', sn); sc = rng.uniform(.004, .013); bake(o, lambda t, p=p, v=v: dict(loc=p+v*t+np.array((0, 0, -.05*t)))); o.scale = (sc,)*3
    move([(0, (-1.0, -6.4, -.9), (0, 0, -.55)), (4, (.3, -6.0, .2), (.1, 0, .35)), (8, (1.4, -6.6, 1.2), (.2, 0, 1.55))], 38, 1.6, lambda t: (0, -.4, 0))

if __name__ == '__main__': run('jelly', build, update)
