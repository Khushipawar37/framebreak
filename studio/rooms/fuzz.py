"""Room 4, Fuzz. The ball grows a coat, opens its eyes, and shakes it all off again."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

HOPS = [(3.5, 4.0, .9), (4.5, 5.0, 1.2), (5.0, 5.5, .6)]
def pos(t):
    if t < 1: return (0, 0, R+2.6*(1-((t+.15)/1.15)**2))
    for a, b, h in [(1, 1.5, .5)]+HOPS:
        if a <= t <= b: return (0, 0, R+4*h*(t-a)*(b-t)/(b-a)**2)
    return (0, 0, R+(2*ss(6.8, 8, t)))
def length(t): return .50*spring(t-1.6, 1.6, 4)*(1-ss(6.35, 6.6, t)) if t > 1.6 else 0
def yaw(t): return .55*ss(2.62, 2.95, t)-1.1*ss(3.0, 3.4, t)+.55*ss(3.42, 3.75, t)+(ss(5.8, 5.9, t)-ss(6.5, 6.6, t))*.5*math.sin((t-5.8)*34)
def squash(t):
    k = sum(math.exp(-6*(t-b))*math.cos(22*(t-b))*.16 for b in (1, 1.5, 4.0, 5.0, 5.5) if t >= b); return 1-k
S, K = 34000, 7
rng = np.random.default_rng(4); d = rng.normal(size=(S, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
var = rng.uniform(.72, 1.1, S); curl = rng.normal(size=(S, 3))*.16; cen = d[rng.integers(0, S, 700)]
clump = cen[np.argmax(d@cen.T, 1)]; H = {}

def lagpath():
    x = np.array(pos(0)); v = np.zeros(3); y0 = 0; w = 0; out = []
    for f in range((N+1)*4):
        t = f/FPS/4; dt = 1/FPS/4; p = np.array(pos(t)); v += ((p-x)*190-v*13)*dt; x = x+v*dt; w += ((yaw(t)-y0)*170-w*12)*dt; y0 += w*dt
        if f % 4 == 0: out.append((p-x, yaw(t)-y0))
    return out

def update(t):
    f = min(N, int(round(t*FPS))); L = length(t); p = np.array(pos(t)); q = squash(t); y = yaw(t); (lag, dy) = H['lag'][f]
    c, s = math.cos(y), math.sin(y); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); n = d@M.T; cl = clump@M.T; cu = curl@M.T
    k = np.linspace(0, 1, K)[None, :, None]; ln = (L*var)[:, None, None]
    P = n[:, None]*(R*.985)+(n[:, None]*(1-.42*k)+cl[:, None]*.42*k+cu[:, None]*k**2)*ln*k
    amp = min(1, L/.4); P[..., 2] -= (k[..., 0]**2)*.16*amp
    P -= np.clip(lag, -.5, .5)[None, None]*(k**1.7)*1.3*amp
    P += np.cross(np.array([0, 0, 1.]), P)*(-dy*.5*k**1.5)
    P[..., 2] = np.maximum((P[..., 2])*q, -p[2]+.006*rng.random((S, 1))); P[..., :2] *= 1/math.sqrt(q); P += p
    e = spring(t-2.0, 2, 5)*(1-ss(6.4, 6.55, t)); show = np.ones(S)
    for sx in (-1, 1):   # part the fur around the eyes instead of letting it grow through them
        a = np.array([sx*.36, -.86, .30]); a = M@(a/np.linalg.norm(a)); c0 = p+a*(R+.24*min(1, L/.35))*np.array([1, 1, q])
        if e > .05:
            show[n@a > 1-.026*min(1, e)] = 0; w = P-c0; g = np.linalg.norm(w, axis=2, keepdims=True); rr = .185*min(1.1, e); P = np.where(g < rr, c0+w/np.maximum(g, 1e-4)*rr, P)
    h = H['hair']; h.position_data.foreach_set('vector', P.astype(np.float32).ravel()); h.attributes['radius'].data.foreach_set('value', (np.linspace(.0052, .0012, K)[None]*show[:, None]*(1 if L > .004 else 0)).astype(np.float32).ravel()); h.update_tag()
    H['obj'].hide_render = L <= .004
    blink = 1-.92*max(math.exp(-((t-b)/.05)**2) for b in (2.6, 4.25, 6.0))
    for o, sx in H['eyes']:
        a = np.array([sx*.36, -.86, .30]); a = M@(a/np.linalg.norm(a)); o.location = p+a*(R+.24*min(1, L/.35))*np.array([1, 1, q]); o.rotation_euler = (0, 0, y); o.scale = (max(e, .001),)*2+(max(e*blink, .001),)

def build(s):
    s.render.use_motion_blur = False
    world(srgb('#ffd3e2'), .55); cyc(srgb('#ff9fc2'), .65, y=6)
    b = ball(); bake(b, lambda t: dict(loc=(0, 0, pos(t)[2]-R*(1-squash(t))), scale=(1/math.sqrt(squash(t)), 1/math.sqrt(squash(t)), squash(t))))
    h = D.hair_curves.new('fur'); h.add_curves([K]*S); h.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in h.attributes else None
    m = mat('fur', RED, .42, Sheen_Weight=.3); nt = m.node_tree; i = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].color = (.42, .008, .012, 1); e[1].color = (*srgb('#ff7a4d'), 1); x = e.new(.55); x.color = (*RED, 1); nt.links.new(i.outputs['Intercept'], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    h.materials.append(m); o = link(D.objects.new('fur', h)); H.update(hair=h, obj=o, lag=lagpath(), eyes=[])
    w = mat('white', (.95, .95, .93), .08, Coat_Weight=1.); k = mat('black', (.006, .006, .008), .05, Coat_Weight=1.)
    for sx in (-1, 1):
        a = obj('eye', lathe('eye', [(.17*math.sin(math.pi*q/20) if 0 < q < 20 else 0, -.17*math.cos(math.pi*q/20)) for q in range(21)], 40), w)
        z = obj('pupil', lathe('pupil', [(.105*math.sin(math.pi*q/20) if 0 < q < 20 else 0, -.105*math.cos(math.pi*q/20)) for q in range(21)], 40), k); z.parent = a; z.location = (-sx*.02, -.082, .012); H['eyes'].append((a, sx))
    area((-4, -3, 6), (0, 0, .6), 3, 330, srgb('#fff4e6')); area((3.5, 3, 4), (0, 0, .7), 2, 330, srgb('#ffd0b0')); area((4, -4, 2), (0, 0, .6), 3, 70, srgb('#c9b6ff'))
    camera([(0, (-1, -7.0, 1.8), (0, 0, 1.1)), (2, (-1.0, -6.6, 1.5), (0, 0, .85)), (3.4, (-.5, -6.8, 1.5), (0, 0, .95)), (4.6, (.8, -8.2, 1.6), (0, 0, 1.15)), (6, (.9, -6.6, 1.4), (0, 0, .85)), (8, (.6, -6.8, 1.8), (0, 0, 1.6))], pos, 52, 2.8)

if __name__ == '__main__': run('fuzz', build, update)
