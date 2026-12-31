"""Hush, a launch film for headphones that do not exist. Every part is modelled, down to the coil and the stitches."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
import kit, stage
SEC = 20; CX = 1.30; OPEN = (7.0, 13.2)
PARTS = [('Shell', 2.75), ('Battery', 2.0), ('Brain', 1.45), ('Driver', .85), ('Mesh', .32), ('Cushion', -.34)]     # name, how far out it slides

def apart(t, i):
    """0 closed, 1 open; the outer parts leave first and come home last."""
    a = OPEN[0]+i*.13; b = OPEN[1]-.0+(5-i)*.05; u = min(1, max(0, (t-a)/1.5)); v = min(1, max(0, (t-b)/.85)); return (1-(1-u)**4)*(1-v*v*v*(v*(v*6-15)+10))

def build(s, plates=True):
    stage.length(SEC); s.cycles.samples = int(os.environ.get('SPP', 16)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    # materials
    paint = mat('paint', srgb('#1f4a3c'), .34, Metallic=.85, Coat_Weight=.35, Coat_Roughness=.25); bump(paint, noise_tex(paint, 420, 2, .5), .05, .002)
    spun = mat('spun', srgb('#2a5f4d'), .26, Metallic=1., Anisotropic=.75); tg = node(spun, 'Tangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'; wire(spun, tg.outputs[0], bsdf(spun).inputs['Tangent']); c = node(spun, 'TexCoord'); L = node(spun, 'VectorMath', operation='LENGTH'); wire(spun, c.outputs['Object'], L.inputs[0]); q = node(spun, 'TexNoise', noise_dimensions='1D', Scale=190., Detail=3.); wire(spun, L.outputs['Value'], q.inputs['W']); bump(spun, q.outputs[0], .10, .002)
    copper = mat('copper', srgb('#e08a56'), .16, Metallic=1.); steel = mat('steel', srgb('#c9ccd0'), .2, Metallic=1.); dark = mat('dark', srgb('#15181a'), .5); wound = mat('wound', srgb('#d9763f'), .28, Metallic=1.)
    hide = mat('hide', srgb('#b8713f'), .5, Coat_Weight=.12, Coat_Roughness=.4, Subsurface_Weight=.05, Subsurface_Scale=.02); c = node(hide, 'TexCoord'); vo = node(hide, 'TexVoronoi', Scale=46., feature='DISTANCE_TO_EDGE'); nz = node(hide, 'TexNoise', Scale=9., Detail=4.); mxv = node(hide, 'MixRGB'); mxv.inputs[0].default_value = .06; wire(hide, c.outputs['Object'], nz.inputs['Vector']); wire(hide, c.outputs['Object'], mxv.inputs[1]); wire(hide, nz.outputs['Color'], mxv.inputs[2]); wire(hide, mxv.outputs[0], vo.inputs['Vector']); bump(hide, ramp(hide, vo.outputs[0], [(0, (0,)*3), (.16, (1,)*3)]), .22, .006)
    wire(hide, ramp(hide, noise_tex(hide, 2.2, 4, .6), [(.3, srgb('#9c5a30')), (.7, srgb('#c8824d'))]), bsdf(hide).inputs['Base Color'])
    thread = mat('thread', srgb('#f3dcc0'), .7)
    board = mat('board', srgb('#0d3b30'), .4, Coat_Weight=.5); gold = mat('gold', srgb('#f0c36a'), .22, Metallic=1.); film_ = mat('film', srgb('#b8743c'), .3, Coat_Weight=1.); cell = mat('cell', srgb('#d9dcdf'), .34, Metallic=.6)
    net = mat('net', srgb('#1a1d1f'), .35, Metallic=.8)
    c = node(net, 'TexCoord'); mp = node(net, 'Mapping'); mp.inputs['Scale'].default_value = (24, 24, 0); wire(net, c.outputs['Object'], mp.inputs[0]); vo = node(net, 'TexVoronoi', Scale=1., Randomness=0.); wire(net, mp.outputs[0], vo.inputs['Vector']); wire(net, ramp(net, vo.outputs['Distance'], [(.30, (0,)*3), (.34, (1,)*3)]), bsdf(net).inputs['Alpha'])
    # a cup: local z points outwards; x is up on the head and a little longer, so the cup is oval
    def cup(sign):
        root = link(D.objects.new('cup', None)); root.location = (sign*CX, 0, 0); root.rotation_euler = (0, sign*math.pi/2, 0); root.scale = (1.17, 1, 1); G = []
        def group(): g = link(D.objects.new('g', None)); g.parent = root; G.append(g); return g
        def add(g, name, me, m, z=0, xy=(0, 0)): o = obj(name, me, m, (*xy, z)); o.parent = g; return o
        g = group(); add(g, 'cap', lathe('cap', smooth_prof([(0, .335), (.30, .335), (.56, .33), (.60, .318)], 5)+smooth_prof([(.615, .318), (.70, .305), (.80, .255), (.865, .17), (.885, .06), (.885, 0), (.85, 0), (.84, .12), (.7, .24), (0, .27)], 5), 160), spun); add(g, 'ring', lathe('ring', [(.598+.012*math.cos(a), .322+.010*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)], 160), copper)
        add(g, 'dot', pill('dot', .022, .33, .342, .004), copper, 0, (-.42 if sign > 0 else -.42, 0))
        g = group(); b = box('cell', (.62, .50, .085), cell, bev=.03, seg=4); b.parent = g; b.location = (-.05, 0, .19); add(g, 'tray', lathe('tray', [(.60, .13), (.66, .13), (.66, .165), (.60, .165), (.60, .13)], 96), dark)
        for k in (-1, 1): w = box('tab', (.10, .05, .02), copper, bev=.005); w.parent = g; w.location = (.30, k*.1, .19)
        g = group(); add(g, 'board', lathe('board', [(0, .10), (.72, .10), (.725, .095), (.725, .08), (.72, .075), (0, .075)], 128), board)
        r = np.random.default_rng(5)
        for x, y, w, h, m in [(0, 0, .22, .22, dark), (.3, .2, .13, .10, dark), (-.32, .18, .12, .16, dark), (-.25, -.3, .15, .09, steel), (.32, -.22, .10, .10, dark), (.05, .42, .12, .06, steel), (.02, -.48, .2, .06, gold)]: b = box('chip', (w, h, .035), m, bev=.005); b.parent = g; b.location = (x, y, .118)
        for k in range(46): a, d = r.uniform(0, 6.28), r.uniform(.18, .66); b = box('smd', (.022, .012, .012), [gold, steel, dark][k % 3], bev=0); b.parent = g; b.location = (d*math.cos(a), d*math.sin(a), .106); b.rotation_euler = (0, 0, int(r.integers(2))*math.pi/2)
        for k in range(5): add(g, 'trace', lathe('trace', [(.46+k*.045, .1005), (.468+k*.045, .1025), (.476+k*.045, .1005)], 128), gold)
        g = group(); add(g, 'magnet', lathe('magnet', [(0, .06), (.27, .06), (.285, .045), (.285, -.03), (.27, -.045), (0, -.045)], 96), steel); add(g, 'basket', lathe('basket', [(.60, -.10), (.66, -.10), (.67, -.09), (.67, -.045), (.66, -.035), (.585, -.035), (.30, .01), (.30, -.012), (.575, -.06), (.60, -.08), (.60, -.10)], 128), dark)
        coil = [];
        for k in range(9): coil += [(.215+.0065*math.cos(a), -.05-.0125*k+.0065*math.sin(a)) for a in np.linspace(0, math.pi, 7)]
        add(g, 'coil', lathe('coil', coil, 96), wound)
        cone = [(0, -.155), (.10, -.150), (.18, -.130), (.215, -.105)]+[(.215+.36*u, -.105-.022*math.sin(u*math.pi)+.007*math.cos(u*math.pi*14)) for u in np.linspace(.03, 1, 70)]; add(g, 'cone', lathe('cone', cone, 160), film_); add(g, 'cring', lathe('cring', [(.575, -.108), (.615, -.112), (.655, -.108), (.655, -.098), (.575, -.098)], 128), copper)
        g = group(); add(g, 'net', lathe('net', [(0, -.15), (.70, -.15)], 128), net); add(g, 'rim', lathe('rim', [(.885, 0), (.885, -.10), (.87, -.15), (.83, -.17), (.70, -.165), (.70, -.14), (.80, -.12), (.84, -.05), (.84, 0)], 160), paint); add(g, 'line', lathe('line', [(.889+.009*math.cos(a), -.008+.009*math.sin(a)) for a in np.linspace(0, 2*math.pi, 13)], 160), copper)
        g = group(); cush = [(.665+.20*np.sign(math.cos(a))*abs(math.cos(a))**.8, -.33+.175*np.sign(math.sin(a))*abs(math.sin(a))**.75) for a in np.linspace(0, 2*math.pi, 49)]; add(g, 'cushion', lathe('cushion', cush, 200), hide)
        for k in range(110):
            a = 2*math.pi*k/110; o = obj('st', STITCH, None, (.845*math.cos(a), .845*math.sin(a), -.215)); o.rotation_euler = (0, 0, a+.12); o.parent = g
        return root, G
    global STITCH; STITCH = lathe('stitch', [(0, -.017), (.0055, -.012), (.0065, 0), (.0055, .012), (0, .017)], 8)
    for v in STITCH.vertices: v.co = (v.co.x, v.co.z, v.co.y)
    STITCH.materials.append(thread)
    root, G = cup(1); rl, GL = cup(-1)
    for i, (g, (_, d)) in enumerate(zip(G, PARTS)): bake(g, lambda t, i=i, d=d: dict(loc=(0, 0, d*apart(t, i))))
    # arms and band
    def tube(pts, r, m, res=24):
        cu = D.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.points.foreach_set('co', np.c_[np.array(pts, float), np.ones(len(pts))].astype(np.float32).ravel()); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = res; cu.materials.append(m); return link(D.objects.new('tube', cu))
    arc = lambda a, k=0: np.array(((1.30+k)*math.cos(a), 0, 1.18+(1.18+k)*math.sin(a)))
    for y in (-.13, .13): tube([(CX, y*.5, 1.0), (CX+.0, y*.8, 1.1)]+[arc(a)+(0, y, 0) for a in np.linspace(.06, math.pi-.06, 26)]+[(-CX, y*.8, 1.1), (-CX, y*.5, 1.0)], .030, steel)
    for sg in (1, -1):
        o = obj('stem', pill('stem', .058, .86, 1.24, .02, 40), copper, (sg*CX, 0, 0)); o.scale = (1, 1.6, 1); o = obj('sock', pill('sock', .078, .84, 1.06, .02, 40), paint, (sg*CX, 0, 0)); o.scale = (1, 1.6, 1)
    n, k = 160, 40; A = np.linspace(.42, math.pi-.42, n); v = []
    for j, a in enumerate(A):
        e = min(1, 6*min(j, n-1-j)/n*1.6+.02)**.5; nrm = np.array((math.cos(a), 0, math.sin(a))); cen = arc(a, -.045)
        for b in np.linspace(0, 2*math.pi, k, endpoint=False): cs, sn = math.cos(b), math.sin(b); v.append(cen+np.array((0, 1, 0))*.215*e*np.sign(cs)*abs(cs)**.6+nrm*.075*e*np.sign(sn)*abs(sn)**.75)
    obj('band', mesh('band', v, [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(n-1) for i in range(k)]+[tuple(range(k)), tuple(reversed(range((n-1)*k, n*k)))]), hide)
    for a in np.linspace(.62, math.pi-.62, 74):
        for y in (-.165, .165): o = obj('st', STITCH, None, arc(a, .032)+(0, y, 0)); o.rotation_euler = Vector((-math.sin(a), 0, math.cos(a))).to_track_quat('Y', 'Z').to_euler()
    # the set: dark at first, then the lights come up on a warm sweep
    sw = mat('sweep', srgb('#e9b98c'), .75); obj('floor', cyc((1, 1, 1), y=9, z=-1.62, r=5).data, None); D.objects['cyc'].data.materials[0] = sw; D.objects.remove(D.objects['floor'])
    W_ = sky([(-1, srgb('#c98a5c')), (0, srgb('#f0c49b')), (1, srgb('#fff0e0'))], .0); bg = W_.node_tree.nodes['Background'].inputs[1]
    key = area((-4.5, -4.5, 5.5), (0, 0, .4), 3.2, 1, srgb('#fff1e0')); fill = area((5.5, -5, 2.5), (0, 0, .3), 4, 1, srgb('#ffd9b8')); rimL = area((-3.6, 3.6, 2.6), (0, 0, .6), 1.4, 1, srgb('#ffe9d2')); rimR = area((4.2, 3.2, 2.2), (0, 0, .4), 1.4, 1, srgb('#ffc79a')); top = area((0, 1.0, 6), (0, 0, 0), 3, 1, srgb('#ffffff')); sweep = area((0, -2, 5), (0, 0, .5), .8, 1, srgb('#fff4e6'))
    up = lambda t: ss(5.4, 7.2, t)
    for f in range(-1, stage.N+2):
        t = f/30; u = up(t); bg.default_value = .012+.5*u; bg.keyframe_insert('default_value', frame=f)
        for l, a, b in ((key, 4, 520), (fill, 0, 260), (rimL, 150*ss(.2, 1.4, t), 230), (rimR, 120*ss(1.0, 2.4, t), 230), (top, 10*ss(1, 3, t), 260), (sweep, 85 if t < 2.2 else 95, 60)): l.data.energy = lerp(a, b, u); l.data.keyframe_insert('energy', frame=f)
        x = lerp(-4.2, 4.2, (t-2.2)/3.6) if t < 6 else 2.5; first = t < 2.2; sweep.location = (4.3, 2.3, lerp(-1.9, 2.3, ss(0, 2.2, t))) if first else (x, -2.4, 3.4); sweep.rotation_euler = (Vector((1.5, 0, .2) if first else (0, 0, .6))-sweep.location).to_track_quat('-Z', 'Y').to_euler()
        for p_ in ('location', 'rotation_euler'): sweep.keyframe_insert(p_, frame=f)
    if not plates: return
    cams(s)

def cams(s):
    """Three close shots, one long take. Cuts are marker changes between cameras."""
    from bpy.types import Scene
    shots = [(0, 2.2, [(0, (2.9, -1.35, .25), (1.45, 0, .15)), (2.2, (2.65, -1.0, .55), (1.5, 0, .22))], 60, 2.2, (1.60, -.3, .2)),
             (2.2, 4.0, [(2.2, (-1.2, -2.2, 3.2), (-.35, 0, 2.2)), (4.0, (-.2, -2.3, 3.35), (.25, 0, 2.28))], 62, 2.4, (0, -.2, 2.36)),
             (4.0, 5.8, [(4.0, (-.15, -2.9, .55), (-.75, 0, .3)), (5.8, (-.45, -2.7, .15), (-.85, 0, 0))], 58, 2.4, (-.85, -.8, .2)),
             (5.8, 20, [(5.8, (3.4, -5.4, 1.0), (.7, 0, .62)), (7.0, (4.0, -5.8, 1.2), (1.3, 0, .55)), (8.8, (5.9, -7.9, 1.8), (2.2, 0, .12)), (12.6, (6.9, -7.4, 1.6), (2.25, 0, .10)), (14.8, (2.3, -10.4, 1.2), (0, 0, .60)), (20, (-1.5, -10.7, 1.1), (0, 0, .58))], 48, 5.6, None)]
    for a, b, k, lens, fs, foc in shots:
        o = move(k, lens, fs, (lambda t, foc=foc: foc) if foc else (lambda t: (lerp(1.6, 2.2, ss(7, 9, t))*(1-ss(13, 14.5, t)), -.5, .2))); m = s.timeline_markers.new(f'c{a}', frame=round(a*30)); m.camera = o
    s.frame_set(0)
    s.camera = s.timeline_markers[0].camera

def track(s):
    """Screen positions of each part, for the callouts."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    build(s); cam = s.timeline_markers[-1].camera; out = []; gap = []; ring = [(.87*math.cos(a), 1.02*math.sin(a)) for a in np.linspace(0, 2*math.pi, 48)]
    Z = [.33, .19, .10, -.05, -.15, -.33]; R_ = [.80, .60, .70, .66, .86, .86]
    for f in range(stage.N):
        s.frame_set(f); t = f/30; row = []
        for i, (_, d) in enumerate(PARTS):
            x = CX+Z[i]+d*apart(t, i); a = w2c(s, cam, Vector((x, 0, R_[i]*1.17*(1 if i % 2 == 0 else -1)))); row.append([round(a.x*1920, 1), round((1-a.y)*1080, 1)])
        out.append(row); edge = lambda sg: [w2c(s, cam, Vector((sg*(CX-k), y, z))).x*1920 for k in (.16, .34, .50) for y, z in ring]; gap.append([round(max(edge(-1))), round(min(edge(1)))])   # the space between the cushions, where the name goes
    json.dump(dict(names=[p[0] for p in PARTS], open=OPEN, frames=out, gap=gap), open(f'{WORK}/hush.json', 'w'))

if __name__ == '__main__':
    if sys.argv[1:2] == ['track']: track(reset())
    else: run('hush', build)
