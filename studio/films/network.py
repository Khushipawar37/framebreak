"""How a machine reads. A network of 42 neurons, really trained, looks at a digit it has never seen.

Every light in the picture is a real number from that network: pixel, signal or answer.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
import kit, stage
SEC = 20
Z = np.load(f'{WORK}/ml/net.npz'); PICK = 32      # a 3 from the test set
X = Z['x'][PICK]; W = [Z[f'W{i}'] for i in range(3)]; B = [Z[f'B{i}'] for i in range(3)]
h1 = np.maximum(X@W[0]+B[0], 0); h2 = np.maximum(h1@W[1]+B[1], 0); z = h2@W[2]+B[2]; P = np.exp(z-z.max()); P /= P.sum()
S = .1                                             # size of one pixel
LY = [0, 3.6, 6.8, 11.4]                            # where each layer stands
pix = np.array([((c-13.5)*S, 0, (13.5-r)*S) for r in range(28) for c in range(28)])
ring = lambda n, y, dx, cols: np.array([((i % cols-(cols-1)/2)*dx, y, ((n-1)//cols/2-i//cols)*dx) for i in range(n)])
L1, L2 = ring(16, LY[1], .72, 4), ring(16, LY[2], .72, 4); L3 = np.array([((i-4.5)*.62, LY[3], 0) for i in range(10)])
T = dict(draw=(.9, 3.6), f1=(5.0, 7.0), f2=(8.6, 10.2), f3=(11.6, 13.0), win=13.6)

def build(s):
    stage.length(SEC); s.cycles.samples = int(os.environ.get('SPP', 12)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.cycles.max_bounces = 5
    sky([(-1, srgb('#07040f')), (0, srgb('#140a26')), (.35, srgb('#0b0717')), (1, srgb('#050309'))], .7)
    fl = mat('floor', srgb('#0b0814'), .22, Specular_IOR_Level=.6); h = noise_tex(fl, 1.2, 6, .6); rough_var(fl, h, .14, .34); obj('floor', mesh('floor', [(-60, -30, -1.75), (60, -30, -1.75), (60, 60, -1.75), (-60, 60, -1.75)], [(0, 1, 2, 3)]), fl)
    hot, cool = srgb('#ff8a2a'), srgb('#4a63ff')
    def lit(name, col, base, rough=.25):          # emission driven by the object colour, so each bead can have its own animated value
        m = mat(name, base, rough, Coat_Weight=.6); oi = node(m, 'ObjectInfo'); sp = node(m, 'SeparateColor'); wire(m, oi.outputs['Color'], sp.inputs[0]); bsdf(m).inputs['Emission Color'].default_value = (*col, 1); wire(m, sp.outputs[0], bsdf(m).inputs['Emission Strength']); return m
    # the 784 pixels
    mp = lit('pixel', srgb('#ffd9a0'), srgb('#1a1430'), .35); tile = box('t', (S*.88, S*.5, S*.88), mp, bev=.012, seg=2); me = D.meshes.new_from_object(tile.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(tile); order = np.zeros(784)
    # light the strokes roughly in the order a hand would draw a 3: along the curve, top to bottom
    rr_, cc = np.divmod(np.arange(784), 28); ang = np.where(rr_ < 14, np.arctan2(rr_-9, cc-12), np.arctan2(rr_-18, cc-12)); order = np.where(rr_ < 14, .5*(ang+math.pi)/(2*math.pi), .5+.5*(ang+math.pi)/(2*math.pi)); order = np.clip(rr_/22, 0, 1)*.8+order*.2
    for k in range(784):
        o = link(D.objects.new('px', me)); o.location = pix[k]; v = float(X[k]); o.color = (0, 0, 0, 1)
        if v > .02:
            t0 = lerp(*T['draw'], order[k])
            for f, q in ((0, 0), (int(t0*30), 0), (int(t0*30)+5, v*5.5), (int(t0*30)+14, v*2.6), (int(T['f1'][0]*30), v*2.6), (int(T['f1'][0]*30)+9, v*5), (int(T['f1'][1]*30)+20, v*1.5)): o.color = (q, 0, 0, 1); o.keyframe_insert('color', frame=f)
            o.keyframe_insert('location', frame=int(t0*30)-1); o.location.y = -.1*v; o.keyframe_insert('location', frame=int(t0*30)+8)
    # neurons: glass beads with a lamp inside
    glass = mat('glass', (1, 1, 1), .04, Transmission_Weight=1, IOR=1.3); bead = lathe('bead', uvball(.17), 48); bead.materials.append(glass); core = lit('core', srgb('#ff9a3c'), srgb('#2a1d4a'), .4); cm = lathe('core', uvball(.10), 32); cm.materials.append(core)
    for pts, act, tt in ((L1, h1, T['f1'][1]), (L2, h2, T['f2'][1])):
        for p, a in zip(pts, act/act.max()):
            o = link(D.objects.new('bead', bead)); o.location = p; c = link(D.objects.new('core', cm)); c.location = p
            for f, q in ((0, .02), (int(tt*30)-4, .02), (int(tt*30)+5, .05+a*14), (int(tt*30)+30, .05+a*4.5)): c.color = (q, 0, 0, 1); c.keyframe_insert('color', frame=f)
            for f, q in ((int(tt*30)-4, .6), (int(tt*30)+6, .6+.75*a), (int(tt*30)+30, .6+.6*a)): c.scale = (q,)*3; c.keyframe_insert('scale', frame=f)
    # answers: ten blocks that rise as far as the network is sure
    for i in range(10):
        m = lit('ans', srgb('#ffb14a') if i == P.argmax() else srgb('#6d7cff'), srgb('#241a44')); hgt = .06+2.3*float(P[i]); o = box('bar', (.44, .44, 1), m, bev=0); ob = o.modifiers.new('b', 'BEVEL'); ob.width = .02; ob.segments = 2; t0 = T['f3'][1]
        def up(t, i=i, hgt=hgt): h = lerp(.06, hgt, max(0, spring(t-t0-.1, .9, 4.5))); return dict(scale=(1, 1, h), loc=(L3[i][0], LY[3], -1.75+h/2))
        bake(o, up)
        for f, q in ((int(t0*30), .03), (int(t0*30)+20, .12+1.15*float(P[i]))): o.color = (q, 0, 0, 1); o.keyframe_insert('color', frame=f)
        n = text(str(i), .62, glow(f'd{i}', srgb('#ffd9a0') if i == P.argmax() else srgb('#5a62a8'), 3 if i == P.argmax() else .5), (L3[i][0], LY[3]-.52, -1.60), (math.radians(38), 0, 0), .004)
    # signals: each line carries activation times weight; warm pushes for, blue pushes against
    def wires(name, A, Bp, C, tt, keep, rad):
        C = C/np.abs(C).max(); idx = np.argsort(-np.abs(C).ravel())[:keep]; idx = idx[np.abs(C).ravel()[idx] > .012]
        for sign, col in ((1, hot), (-1, cool)):
            cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 1; cu.use_fill_caps = False; pulse = D.curves.new(name+'p', 'CURVE'); pulse.dimensions = '3D'; pulse.bevel_depth = rad*1.35; pulse.bevel_resolution = 1
            for k in idx:
                i, j = divmod(k, C.shape[1]); w = C[i, j]
                if w*sign <= 0: continue
                a, b = Vector(A[i]), Vector(Bp[j]); d = (b.y-a.y)
                for c in (cu, pulse):
                    sp = c.splines.new('BEZIER'); sp.bezier_points.add(1)
                    for q, pt, s_ in ((sp.bezier_points[0], a, 1), (sp.bezier_points[1], b, -1)): q.co = pt; q.handle_left = pt-Vector((0, d*.42*s_, 0)) if s_ > 0 else pt+Vector((0, d*.42*s_, 0)); q.handle_right = pt+Vector((0, d*.42, 0)); q.radius = .25+1.1*abs(w)**.6
                    sp.resolution_u = 14
            cu.materials.append(glow(name+'m', col, .34)); pulse.materials.append(glow(name+'pm', tuple(.45+.55*c for c in col) if sign > 0 else tuple(.25+.75*c for c in col), 4.5))
            for c in (cu, pulse):
                o = link(D.objects.new(name, c)); o.visible_shadow = False; c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = 'SPLINE'
            for f in range(int(tt[0]*30)-1, int(tt[1]*30)+16):
                u = (f/30-tt[0])/(tt[1]-tt[0]); e = min(1, max(0, u)); e = e*e*(3-2*e); cu.bevel_factor_end = e; cu.keyframe_insert('bevel_factor_end', frame=f); pulse.bevel_factor_end = e; pulse.bevel_factor_start = min(1, max(0, e-.07*min(1, max(0, 1.35-u)*3))) if u < 1.35 else 1; pulse.keyframe_insert('bevel_factor_end', frame=f); pulse.keyframe_insert('bevel_factor_start', frame=f)
    wires('w1', pix, L1, X[:, None]*W[0], T['f1'], 900, .0042); wires('w2', L1, L2, h1[:, None]*W[1], T['f2'], 150, .0075); wires('w3', L2, L3+np.array((0, 0, -1.6)), h2[:, None]*W[2], T['f3'], 110, .0085)
    area((-4, -4, 5), (0, 1, 0), 3, 160, srgb('#8a7bff')); area((6, 6, 5), (0, 6, 0), 4, 240, srgb('#ff9a6a')); area((0, 14, 4), (0, 8, 0), 5, 160, srgb('#6a7bff'))
    foc = [(0, 0), (4.8, 0), (7.0, LY[1]), (8.6, LY[1]), (10.2, LY[2]), (11.4, LY[2]), (13., LY[3]), (16.4, LY[3]), (18.2, 4), (20, 4)]
    keys = [(0, (-.5, -3.7, .1), (-.55, 0, .12)), (3.8, (-.95, -5.6, .15), (-.95, 0, .02)), (5.6, (-4.2, -3.4, 1.0), (-.2, 1.2, -.05)), (7.6, (-5.2, 1.0, 1.2), (.0, 3.0, -.25)), (9.6, (-5.0, 4.0, 1.3), (.2, 5.9, -.35)), (11.4, (-6.3, 4.6, 1.25), (.2, 8.6, -.5)), (13.4, (-6.0, 5.2, .85), (.35, 10.7, -.75)), (16.2, (-5.5, 5.5, .7), (.3, 10.9, -.72)), (18.2, (-8.8, -3.4, 3.2), (.5, 5.2, -.75)), (20, (-9.3, -3.7, 3.35), (.5, 5.2, -.75))]
    pt = lambda t: np.array((0, np.interp(t, *zip(*foc)), 0)); cam = move(keys, 36, 5.6, pt); cam.data.dof.use_dof = True

def track(s):
    """Where the top of the winning bar is on screen, so the titles can stand a number on it."""
    import json; from bpy_extras.object_utils import world_to_camera_view as w2c
    build(s); i = int(P.argmax()); out = []
    for f in range(stage.N):
        s.frame_set(f); h = lerp(.06, .06+2.3*float(P[i]), max(0, spring(f/30-T['f3'][1]-.1, .9, 4.5))); a = w2c(s, s.camera, Vector((L3[i][0], LY[3], -1.75+h))); b = w2c(s, s.camera, Vector((L3[i][0], LY[3], -1.15+h))); out.append([round(a.x*1920, 1), round((1-a.y)*1080, 1), round((b.y-a.y)*1080, 1)])
    json.dump(out, open(f'{WORK}/network.json', 'w'))

if __name__ == '__main__':
    if sys.argv[1:2] == ['track']: track(reset())
    else: print('says', P.argmax(), P.max()); run('network', build)
