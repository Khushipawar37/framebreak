"""Rain. The city after midnight, seen through a wet window."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def drop_mesh(k, rng):
    me = lathe('drop', [(math.cos(a)**.8 if i < 9 else 0, .62*math.sin(a)) for i, a in enumerate(np.linspace(0, math.pi/2, 10))], 26)
    for v in me.vertices:
        r = 1+.16*noise.noise(Vector((v.co.x*1.4+k*5, v.co.y*1.4, 0))); v.co.x *= r; v.co.y *= r*(1+.18*max(0, -v.co.y))
    return me
def build(s):
    s.cycles.max_bounces = 10
    sky([(-1, (.004, .005, .010)), (-.12, (.03, .02, .03)), (0, (.20, .10, .09)), (.12, (.07, .045, .10)), (.4, (.012, .018, .05)), (1, (.002, .004, .012))], 1)
    rng = np.random.default_rng(12); g = mat('drop', (1, 1, 1), 0., Transmission_Weight=1., IOR=1.33); dm = []
    for k in range(6): d = drop_mesh(k, rng); d.materials.append(g); dm.append(d)
    rx = (math.pi/2, 0, 0); X, Z = 3.6, 2.1
    # slow runners: they stick, then let go
    runs = []
    for i in range(17):
        x = rng.uniform(-X, X); z = rng.uniform(.2, 4.2); r = rng.uniform(.055, .095); st = np.cumsum(rng.uniform(.25, 1.1, 14)); jump = rng.uniform(.15, 1.1, 14); wob = rng.uniform(0, 6)
        path = lambda t, z=z, st=st, jump=jump: z-sum(j*ss(a, a+.55, t) for a, j in zip(st, jump))-.05*t
        def st_(t, x=x, r=r, path=path, wob=wob): q = path(t); v = (path(t-.05)-path(t+.05))/.1; k = min(1.1, v*.55); return dict(loc=(x+.05*math.sin(q*2.3+wob), 0, q), rot=rx, scale=(r*(1-.12*k), r*(1+.75*k), r*.9))
        bake(obj('run', dm[i % 6]), st_); runs.append((x, r, path, wob))
        for _ in range(26):   # the beads each one leaves behind
            zz = rng.uniform(-2.3, z); t_ = next((q/FPS for q in range(N) if path(q/FPS) < zz), None)
            if t_ is None: continue
            rr = r*rng.uniform(.16, .42); bake(obj('bead', dm[_ % 6]), lambda t, x=x, zz=zz, t_=t_, rr=rr, wob=wob: dict(loc=(x+.05*math.sin(zz*2.3+wob)+rr*.2, 0, zz), rot=rx, scale=rr*max(.001, ss(t_, t_+.12, t))))
    n = 0; pts = []
    while n < 2300:
        x, z = rng.uniform(-X, X), rng.uniform(-Z, Z); r = min(.10, .014*(1+rng.pareto(1.7)))
        if any((x-a)**2+(z-b)**2 < (r+c)**2*1.1 for a, b, c in pts[-1500:]): continue
        pts.append((x, z, r)); o = obj('d', dm[n % 6], None, (x, 0, z)); o.rotation_euler = rx; o.scale = (r, r*rng.uniform(1, 1.25), r*.85); n += 1
        kill = [next((q/FPS for q in range(N) if path(q/FPS) < z), None) for a, c, path, w_ in runs if abs(x-a-.05*math.sin(z*2.3+w_)) < c*1.05 and path(0) > z]; kill = [k for k in kill if k]
        if kill:
            k = min(kill); sc = tuple(o.scale)
            for f, v in ((0, 1), (int(k*FPS)-1, 1), (int(k*FPS)+1, .001)): o.scale = tuple(a*v for a in sc); o.keyframe_insert('scale', frame=f)
    col = ['#ff7a2e', '#ffb648', '#ff3d3d', '#37d0ff', '#ff4fa3', '#fff0cf', '#4c7bff', '#4dffb0']; ms = [glow('b', srgb(c), 26) for c in col]; me = [lathe('b', uvball(1, 14), 20) for c in col]; [a.materials.append(b) for a, b in zip(me, ms)]
    for i in range(210):
        y = rng.uniform(16, 60); k = rng.choice(8, p=(.24, .22, .10, .10, .08, .12, .08, .06)); o = obj('light', me[k], None, (rng.uniform(-1, 1)*y*.55, y, rng.normal(.02, .16)*y+.5)); o.scale = (rng.uniform(.05, .13)*(y/25),)*3
        if i % 7 == 0:
            p, w_ = rng.uniform(0, 6), rng.uniform(4, 9); sc = o.scale[0]; bake(o, lambda t, p=p, w_=w_, sc=sc: dict(scale=sc*(.75+.3*math.sin(t*w_+p))))
    for i in range(16):   # traffic
        d = 1 if i % 2 else -1; y = 22+8*(i % 3); x0 = rng.uniform(-24, 24); v = rng.uniform(2.6, 4.4)
        for q in (-.35, .35): o = obj('car', me[5 if d > 0 else 2], None); o.scale = (.13,)*3; bake(o, lambda t, x0=x0, q=q, y=y, d=d, v=v: dict(loc=(x0+q+d*v*t, y, -3.4)))
    area((-3, -2, 4), (0, 0, 0), 2, 14, srgb('#9ab8ff'))
    move([(0, (-.7, -3.1, .15), (-.35, 0, .1)), (8, (.65, -2.5, -.12), (.4, 0, -.05))], 45, .95, lambda t: (0, R*.8, 0))

if __name__ == '__main__': run('rain', build)
