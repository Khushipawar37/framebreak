"""Cabin. Snow all night, and one window still lit."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def gnd(X, Y): return 1.5*fbm(X, Y, 11, 4, .45, 3)+7*np.clip((Y-14)/34, 0, 2)**1.6*(.5+fbm(X, Y, 24, 3, .5, 8))+.9*np.clip((np.abs(X)-7)/12, 0, 2)-.75*np.exp(-((X-1-1.6*np.sin(Y*.28))/1.0)**2)*(Y < 7.5)-.75
def h(x, y): return float(gnd(np.array([[x]], float), np.array([[y]], float))[0, 0])
def build(s):
    sky([(-1, srgb('#0a1430')), (0, srgb('#2c4a80')), (.10, srgb('#1d2f66')), (.4, srgb('#0c1640')), (1, srgb('#050a24'))], .75); HZ = srgb('#263f74')
    sn = mat('snow', srgb('#f0f5ff'), .55, Subsurface_Weight=.45, Subsurface_Scale=.25, Subsurface_Radius=(.5, .7, 1)); bump(sn, noise_tex(sn, 7, 8, .65), .30, .05); haze(sn, HZ, 14, 90, .8, .9); grid('ground', -40, 40, -10, 75, 480, 480, gnd, sn)
    lg = wood('log', srgb('#24120a'), srgb('#6b3d20'), 1.1, .7, (.6, 6, 6)); bark = mat('bark', srgb('#2a1a12'), .9); gl = mat('pane', srgb('#ffb347'), .3, Emission_Color=(*srgb('#ff8a24'), 1), Emission_Strength=3.2); W, D_, H = 4.6, 3.6, 2.3; cx, cy = 1.4, 11.0; cz = h(cx, cy)-.10
    root = link(D.objects.new('cabin', None)); root.location = (cx, cy, cz); root.rotation_euler = (0, 0, -.38)
    lm = pill('log', .155, -.5, .5, .02, 20); lm.materials.append(lg)
    for i in range(9):
        z = .13+i*.27
        for sy in (-1, 1): o = obj('log', lm, None, (0, sy*D_/2, z)); o.rotation_euler = (0, math.pi/2, 0); o.scale = (1, 1, W+.7); o.parent = root
        for sx in (-1, 1): o = obj('log', lm, None, (sx*W/2, 0, z+.135)); o.rotation_euler = (math.pi/2, 0, 0); o.scale = (1, 1, D_+.7); o.parent = root
    for i in range(6):
        for sx in (-1, 1): o = obj('gable', lm, None, (sx*W/2, 0, H+.18+i*.27)); o.rotation_euler = (math.pi/2, 0, 0); o.scale = (1, 1, (D_+.1)*(1-(i+.4)/6.4)); o.parent = root
    pit = math.atan2(1.85, D_/2+.1)
    for sy in (-1, 1):
        o = box('roof', (W+1.3, 2.95, .10), lg, (0, sy*1.12, H+.92), .02); o.rotation_euler = (-sy*pit, 0, 0); o.parent = root
        v = [(x, y, .30+.10*noise.noise(Vector((x*1.1+9*sy, y*1.4, 0)))-.28*max(abs(x)/(W/2+.72), abs(y)/1.54)**10) for y in np.linspace(-1.54, 1.54, 40) for x in np.linspace(-W/2-.72, W/2+.72, 70)]; q = obj('cap', mesh('cap', v, [(i*70+j, i*70+j+1, (i+1)*70+j+1, (i+1)*70+j) for i in range(39) for j in range(69)]), sn, (0, sy*1.12, H+.95)); q.rotation_euler = (-sy*pit, 0, 0); q.parent = root
    for x, z, a, b in ((-1.25, 1.22, .92, .92), (1.45, 1.22, .92, .92)):
        box('pane', (a, .06, b), gl, (x, -D_/2-.13, z), .005).parent = root
        for sz, lo in (((a+.2, .12, .11), (0, b/2+.05)), ((a+.2, .12, .11), (0, -b/2-.05)), ((.11, .12, b+.2), (a/2+.05, 0)), ((.11, .12, b+.2), (-a/2-.05, 0)), ((.05, .11, b), (0, 0)), ((a, .11, .05), (0, 0))): box('f', sz, bark, (x+lo[0], -D_/2-.16, z+lo[1]), .01).parent = root
        l = area((0, 0, 0), (0, -1, 0), .9, 95, srgb('#ff9d42')); l.parent = root; l.location = (x, -D_/2-.24, z); l.rotation_euler = (math.radians(68), 0, 0)
    box('door', (.95, .10, 1.85), mat('door', srgb('#7a1f1a'), .55), (.10, -D_/2-.14, .95), .02).parent = root; box('chim', (.62, .62, 1.7), mat('stone', srgb('#4a4a52'), .9), (1.3, .55, H+1.9), .05).parent = root; box('cs', (.74, .74, .18), sn, (1.3, .55, H+2.82), .08).parent = root
    # smoke: soft discs that rise, grow and thin out
    sm = mat('smoke', (1, 1, 1), 1); nt = sm.node_tree; out = nt.nodes['Material Output']; lw = node(sm, 'LayerWeight'); lw.inputs[0].default_value = .5; tr = node(sm, 'BsdfTransparent'); df = node(sm, 'BsdfDiffuse'); df.inputs[0].default_value = (*srgb('#9fb2dc'), 1); oi = node(sm, 'ObjectInfo'); mx = node(sm, 'MixShader'); mu = node(sm, 'Math', operation='MULTIPLY'); wire(sm, ramp(sm, lw.outputs['Facing'], [(0, (.20,)*3), (.8, (0, 0, 0))]), mu.inputs[0]); wire(sm, oi.outputs['Alpha'], mu.inputs[1]); wire(sm, mu.outputs[0], mx.inputs[0]); wire(sm, tr.outputs[0], mx.inputs[1]); wire(sm, df.outputs[0], mx.inputs[2]); wire(sm, mx.outputs[0], out.inputs['Surface']); s.cycles.transparent_max_bounces = 40; pm = lathe('puff', uvball(1, 14), 24); pm.materials.append(sm)
    rng = np.random.default_rng(5); base = root.rotation_euler.to_matrix() @ Vector((1.3, .55, H+2.9))
    for i in range(34):
        o = obj('puff', pm); p = i/34; j = rng.normal(size=2)*.15
        def age(t, p=p): return (t*.16+p) % 1
        bake(o, lambda t, j=j, age=age: (lambda a: dict(loc=(cx+base.x+j[0]*a*3+1.9*a**1.4, cy+base.y+j[1]*a*3, cz+base.z+4.2*a), scale=.16+.95*a))(age(t)))
        for f in range(-1, N+2): a = age(f/FPS); o.color = (1, 1, 1, ss(0, .08, a)*(1-a)**1.6); o.keyframe_insert('color', frame=f)
    # pines
    gr = mat('pine', srgb('#17352c'), .8); haze(gr, HZ, 14, 90, .8, .9); trees = []
    for k in range(5):
        r = np.random.default_rng(k); vs, fs, mi = [], [], []; L = 11
        for q in range(L):
            z0 = .55+q*.40; R_ = 1.45*(1-q/L)**.85+.10; K = 44; c0 = len(vs)
            for ring in range(4):
                for i in range(K): a = math.tau*i/K; jag = 1+.24*(1 if i % 2 else -1)*(ring/3)+.16*noise.noise(Vector((math.cos(a)*3+k*9, math.sin(a)*3, q))); rr = max(.02, R_*ring/3*jag); vs.append((rr*math.cos(a), rr*math.sin(a), z0+.62-.62*(ring/3)**1.35-.14*(ring/3)*(i % 2)+(.05 if ring else .08)))
            for ring in range(3):
                for i in range(K): fs.append((c0+ring*K+i, c0+(ring+1)*K+i, c0+(ring+1)*K+(i+1) % K, c0+ring*K+(i+1) % K)); mi.append(1 if noise.noise(Vector((i*.23, q*1.7, k*3))) > -.12 and ring < 3 else 0)
        me = mesh('pine', vs, fs); me.materials.append(gr); me.materials.append(sn); me.polygons.foreach_set('material_index', mi); trees.append(me)
    n = 0
    while n < 190:
        y = rng.uniform(4, 68); x = rng.uniform(-1, 1)*(8+y*.62)
        q = np.clip(((x+3.6)*5+(y+6.4)*17.4)/(25+302.8), 0, 1.1)
        if math.hypot(x+3.6-5*q, y+6.4-17.4*q) < 5.6 or (abs(x-cx) < 5.4 and 5 < y < 15.5) or (abs(x-1) < 4.2 and y < 12): continue
        k = rng.uniform(.75, 1.7)*(1+.004*y); o = obj('pine', trees[n % 5], None, (x, y, h(x, y)-.25)); o.scale = (k, k, k*rng.uniform(.95, 1.35)); o.rotation_euler = (0, 0, rng.uniform(0, 6)); n += 1
    fk = lathe('flake', uvball(1, 5), 8); fk.materials.append(mat('fl', (.95, .97, 1), .6, Emission_Color=(.8, .88, 1, 1), Emission_Strength=.25))
    for i in range(1500):
        p = np.array((rng.uniform(-9, 9), rng.uniform(-7, 15), rng.uniform(-1, 9))); v = rng.uniform(.7, 1.2); ph = rng.uniform(0, 6, 2); o = obj('fl', fk); o.scale = (rng.uniform(.010, .024),)*3; bake(o, lambda t, p=p, v=v, ph=ph: dict(loc=(p[0]+.25*math.sin(t*.9+ph[0])+.22*t, p[1]+.2*math.sin(t*.7+ph[1]), (p[2]-v*t+1) % 10-1)))
    sun((.55, .62, -.62), .55, srgb('#a9c4ff'), .02)
    move([(0, (-3.6, -6.4, 2.5), (1.0, 11, 2.0)), (8, (-.4, -.6, 1.75), (1.35, 11, 2.0))], 35, 3.2, lambda t: (1, 9, 1.5))

if __name__ == '__main__': run('cabin', build)
