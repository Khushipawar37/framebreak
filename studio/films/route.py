"""Around the world. Seven flights west from Delhi and home again, over the real Earth.

Land and city lights are NASA's Blue Marble and Black Marble, clouds are from Solar System Scope (CC BY 4.0).
The line follows great circles, which is how planes actually fly. One unit is one Earth radius.
"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
import kit, stage
SEC = 24
CITIES = [('Delhi', 28.56, 77.10), ('Istanbul', 41.26, 28.74), ('Paris', 49.01, 2.55), ('New York', 40.64, -73.78), ('San Francisco', 37.62, -122.38), ('Tokyo', 35.55, 139.78), ('Singapore', 1.36, 103.99), ('Delhi', 28.56, 77.10)]
KM = 6371.

def geo(lat, lon): a, b = np.radians(lat), np.radians(lon); return np.array((np.cos(a)*np.cos(b), np.cos(a)*np.sin(b), np.sin(a)))
def slerp(a, b, u): w = math.acos(np.clip(a@b, -1, 1)); return (math.sin((1-u)*w)*a+math.sin(u*w)*b)/math.sin(w)
P = [geo(a, b) for _, a, b in CITIES]
ANG = [math.acos(P[i]@P[i+1]) for i in range(7)]; CUM = np.concatenate(([0], np.cumsum(ANG))); TOTAL = CUM[-1]
T0, T1 = 3.4, 20.2                       # the flying part
_w = np.array([a**.55 for a in ANG]); STOP = T0+(T1-T0)*np.concatenate(([0], np.cumsum(_w)/_w.sum()))
def flown(t):
    """Angle covered at time t. Slows into every city, never quite stops."""
    if t <= T0: return 0.
    if t >= T1: return TOTAL
    i = int(np.searchsorted(STOP, t, 'right'))-1; u = (t-STOP[i])/(STOP[i+1]-STOP[i]); e = .22*u+.78*(u*u*u*(u*(u*6-15)+10)); return CUM[i]+ANG[i]*e
def point(s, lift=True):
    s = min(max(s, 0), TOTAL); i = min(6, int(np.searchsorted(CUM, s, 'right'))-1); u = (s-CUM[i])/ANG[i]
    return slerp(P[i], P[i+1], min(1, max(0, u)))*(1+(.0045+.05*ANG[i]*math.sin(math.pi*u)**.8 if lift and 0 < u < 1 else .0045 if lift else 0))

# ---- camera: north stays up, the lens trails the plane from the south so the horizon sits at the top
_t = np.arange(-60, SEC*30+61)/30; _g = np.exp(-.5*(np.arange(-24, 25)/9)**2); _g /= _g.sum()
_h = np.array([point(flown(t), False) for t in _t]); _h = np.stack([np.convolve(np.pad(_h[:, k], 24, 'edge'), _g, 'valid') for k in range(3)], 1); _h /= np.linalg.norm(_h, axis=1)[:, None]
_lat = np.degrees(np.arcsin(_h[:, 2])); _lon = np.degrees(np.unwrap(np.arctan2(_h[:, 1], _h[:, 0])))
def spl(k, t):
    T = [a for a, _ in k]; V = [b for _, b in k]
    if t <= T[0]: return V[0]
    if t >= T[-1]: return V[-1]
    i = int(np.searchsorted(T, t, 'right'))-1; return lerp(V[i], V[i+1], ss(T[i], T[i+1], t))
def dist(t):
    d = [(0, 4.6), (.6, 4.5), (3.5, .62)]
    for i in range(7): m = (STOP[i]+STOP[i+1])/2; d += [(m, .56+.62*min(1, ANG[i]/1.1)), (STOP[i+1], .6)]
    d = [q for q in d if q[0] < T1-.2]+[(T1+.1, .62), (T1+2.5, 3.05), (SEC, 2.95)]; return spl(d, t)
def view(t):
    lat = float(np.interp(t, _t, _lat)); lon = float(np.interp(t, _t, _lon)); far = ss(.9, 3.6, dist(t))
    lon += spl([(0, 58), (3.6, 0), (T1+.1, 0), (SEC, 34)], t); lat = lerp(lat, 20, far)
    up = geo(lat, lon); east = np.array((-math.sin(math.radians(lon)), math.cos(math.radians(lon)), 0)); north = np.cross(up, east)
    tilt = math.radians(lerp(43, 0, far)); d = dist(t); aim = up*lerp(1.01, 0, far)+north*lerp(.05, 0, far)
    pos = aim+(up*math.cos(tilt)-north*math.sin(tilt))*(d+far); return pos, aim, north, lon
def sundir(t):
    """Hours pass on the way: afternoon in Delhi, night over New York, sunrise on the Pacific."""
    lon = view(t)[3]; h = spl([(0, 38), (3.6, 42), (STOP[2], 74), (STOP[3], 112), (STOP[4], 150), ((STOP[4]+STOP[5])/2+.2, 262), (STOP[5], 300), (STOP[7], 335), (SEC, 372)], t)
    return geo(14, lon-h)

def image(m, f, data=False):
    n = node(m, 'TexImage'); n.image = D.images.load(f'{WORK}/earth/{f}', check_existing=True); n.interpolation = 'Cubic'
    if data: n.image.colorspace_settings.name = 'Non-Color'
    return n
def M(m, op, a, b=None, c=None, clamp=False):
    n = node(m, 'Math', operation=op); n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: wire(m, v, n.inputs[i])
    return n.outputs[0]
def V(m, op, a, b=None):
    n = node(m, 'VectorMath', operation=op)
    for i, v in enumerate((a, b)):
        if v is not None: wire(m, v, n.inputs[i])
    return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH') else n.outputs[0]
SUNS = []
def sunlit(m, vec):
    c = node(m, 'CombineXYZ'); SUNS.append(c); return V(m, 'DOT_PRODUCT', vec, c.outputs[0])
def globe(name, r, m, ns=256, seg=512):
    la = np.linspace(-90, 90, ns+1); lo = np.linspace(-180, 180, seg+1); A, B = np.meshgrid(la, lo, indexing='ij'); v = geo(A, B).transpose(1, 2, 0).reshape(-1, 3)*r
    i = np.arange((ns+1)*(seg+1)).reshape(ns+1, seg+1); f = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4); me = D.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True]*len(f))
    uv = np.stack(((B+180)/360, (A+90)/180), -1).reshape(-1, 2)[f.ravel()]; me.uv_layers.new().data.foreach_set('uv', uv.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices((v/r).tolist()); return obj(name, me, m)

def plane_mesh():
    """A small airliner, nose along +x, about one unit long."""
    prof = [(0, -.5), (.012, -.47), (.03, -.36), (.045, -.22), (.05, -.05), (.05, .3), (.044, .4), (.028, .47), (0, .5)]; b = lathe('jet', smooth_prof(prof, 5), 24); vs = [Vector((v.co.z, v.co.x, v.co.y)) for v in b.vertices]; fs = [tuple(p.vertices) for p in b.polygons]
    def slab(pts, th, up=(0, 0, 1)):
        o = len(vs); u = Vector(up); vs.extend([Vector(p)+u*th/2 for p in pts]+[Vector(p)-u*th/2 for p in pts]); n = len(pts); fs.append(tuple(o+i for i in range(n))); fs.append(tuple(o+n+i for i in reversed(range(n)))); fs.extend((o+i, o+(i+1) % n, o+n+(i+1) % n, o+n+i) for i in range(n))
    for s in (1, -1):
        slab([(.13, s*.03, -.015), (-.1, s*.48, .03), (-.155, s*.48, .03), (-.07, s*.03, -.015)], .010); slab([(-.36, s*.02, .02), (-.46, s*.17, .03), (-.495, s*.17, .03), (-.45, s*.02, .02)], .007)
        e = lathe('e', smooth_prof([(0, -.05), (.017, -.045), (.022, 0), (.021, .05), (.014, .052), (0, .04)], 3), 14); o = len(vs); vs.extend(Vector((v.co.z+.055, s*.17+v.co.x, v.co.y-.032)) for v in e.vertices); fs.extend(tuple(o+i for i in p.vertices) for p in e.polygons)
    slab([(-.33, 0, .04), (-.46, 0, .19), (-.5, 0, .19), (-.47, 0, .03)], .008, (0, 1, 0)); return mesh('jet', vs, fs)

def build(s):
    stage.length(SEC); SUNS.clear(); s.cycles.samples = int(os.environ.get('SPP', 10)); s.cycles.max_bounces = 4; s.cycles.transparent_max_bounces = 12
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .35
    world((0, 0, 0), 1); w = s.world; c = node(w, 'TexCoord'); vo = node(w, 'TexVoronoi', Scale=300.); wire(w, c.outputs['Generated'], vo.inputs['Vector']); wn = node(w, 'TexWhiteNoise'); wire(w, vo.outputs['Position'], wn.inputs[0]); st = ramp(w, vo.outputs['Distance'], [(0, (1,)*3), (.05, (0,)*3)])
    wire(w, M(w, 'MULTIPLY', st, M(w, 'POWER', wn.outputs['Value'], 7.)), w.node_tree.nodes['Background'].inputs[0])
    # surface
    e = mat('earth', (1, 1, 1), .8); d = image(e, 'day.jpg'); hs = node(e, 'HueSaturation', Saturation=1.22, Value=1.25); wire(e, d.outputs[0], hs.inputs['Color']); sp = node(e, 'SeparateColor'); wire(e, d.outputs[0], sp.inputs[0])
    sea = M(e, 'MULTIPLY', M(e, 'SUBTRACT', sp.outputs[2], M(e, 'MULTIPLY', sp.outputs[0], 1.25)), 60., clamp=True); sea = M(e, 'MULTIPLY', sea, M(e, 'LESS_THAN', sp.outputs[0], .13))
    mx = node(e, 'MixRGB'); wire(e, sea, mx.inputs[0]); wire(e, hs.outputs[0], mx.inputs[1]); dk = node(e, 'MixRGB', blend_type='MULTIPLY'); dk.inputs[0].default_value = 1; wire(e, hs.outputs[0], dk.inputs[1]); dk.inputs[2].default_value = (.36, .52, .5, 1); wire(e, dk.outputs[0], mx.inputs[2]); wire(e, mx.outputs[0], bsdf(e).inputs['Base Color'])
    rf = node(e, 'MapRange'); rf.inputs['To Min'].default_value = .85; rf.inputs['To Max'].default_value = .34; wire(e, sea, rf.inputs['Value']); wire(e, rf.outputs[0], bsdf(e).inputs['Roughness']); bsdf(e).inputs['Specular IOR Level'].default_value = .3
    g = node(e, 'NewGeometry'); mu = sunlit(e, g.outputs['Normal']); dark = node(e, 'MapRange'); dark.inputs['From Min'].default_value = .10; dark.inputs['From Max'].default_value = -.16; wire(e, mu, dark.inputs['Value'])
    ng = image(e, 'night.png', True); lit = M(e, 'MULTIPLY', M(e, 'POWER', ng.outputs[0], 1.5), M(e, 'MULTIPLY', dark.outputs[0], 7.)); em = bsdf(e).inputs; em['Emission Strength'].default_value = 1; lc = node(e, 'VectorMath', operation='SCALE'); lc.inputs[0].default_value = (1, .60, .26); wire(e, lit, lc.inputs['Scale']); mn = node(e, 'VectorMath', operation='SCALE'); wire(e, mx.outputs[0], mn.inputs[0]); wire(e, M(e, 'MULTIPLY', dark.outputs[0], .035), mn.inputs['Scale']); mt = node(e, 'VectorMath', operation='MULTIPLY'); wire(e, mn.outputs[0], mt.inputs[0]); mt.inputs[1].default_value = (.5, .75, 1.3); wire(e, V(e, 'ADD', lc.outputs[0], mt.outputs[0]), em['Emission Color'])  # city lights over a little moonlight
    globe('earth', 1, e)
    # clouds: a thin shell that throws real shadows
    k = mat('cloud', (1, 1, 1), 1, Specular_IOR_Level=0); ci = image(k, 'cloud.png', True); a = node(k, 'MapRange'); a.inputs['From Min'].default_value = .24; a.inputs['From Max'].default_value = 1; a.inputs['To Max'].default_value = .86; wire(k, ci.outputs[0], a.inputs['Value']); wire(k, a.outputs[0], bsdf(k).inputs['Alpha']); bump(k, ci.outputs[0], .5, .012); co = globe('clouds', 1.0022, k); bake(co, lambda t: dict(rot=(0, 0, math.radians(-14+t*.25))))
    # air: brightness worked out from how close the line of sight passes to the ground
    q = mat('air', (0, 0, 0)); nt = q.node_tree; g = node(q, 'NewGeometry'); b = V(q, 'LENGTH', V(q, 'CROSS_PRODUCT', g.outputs['Position'], g.outputs['Incoming']))
    above = M(q, 'EXPONENT', M(q, 'MULTIPLY', M(q, 'SUBTRACT', b, 1.), -95.)); below = M(q, 'POWER', M(q, 'MINIMUM', b, 1.), 9.); below = M(q, 'MULTIPLY_ADD', below, .75, .022); lim = M(q, 'GREATER_THAN', b, 1.); I = M(q, 'ADD', M(q, 'MULTIPLY', lim, above), M(q, 'MULTIPLY', M(q, 'SUBTRACT', 1., lim), below))
    mu = sunlit(q, V(q, 'NORMALIZE', g.outputs['Position'])); day = node(q, 'MapRange', interpolation_type='SMOOTHSTEP'); day.inputs['From Min'].default_value = -.22; day.inputs['From Max'].default_value = .4; wire(q, mu, day.inputs['Value'])
    tint = ramp(q, M(q, 'MULTIPLY_ADD', mu, .5, .5, True), [(.42, srgb('#1c2f6e')), (.49, srgb('#e8683a')), (.53, srgb('#f0b48c')), (.59, srgb('#5aa8ff')), (1, srgb('#3f8dff'))])
    E_ = node(q, 'Emission'); wire(q, tint, E_.inputs[0]); wire(q, M(q, 'MULTIPLY', I, M(q, 'MULTIPLY_ADD', day.outputs[0], .8, .012)), E_.inputs[1]); T = node(q, 'BsdfTransparent'); A = node(q, 'AddShader'); wire(q, E_.outputs[0], A.inputs[0]); wire(q, T.outputs[0], A.inputs[1]); X = node(q, 'MixShader'); wire(q, g.outputs['Backfacing'], X.inputs[0]); wire(q, A.outputs[0], X.inputs[1]); wire(q, T.outputs[0], X.inputs[2]); wire(q, X.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    ao = globe('air', 1.05, q, 128, 256); ao.visible_shadow = ao.visible_diffuse = ao.visible_glossy = False
    # sun
    l = D.lights.new('sun', 'SUN'); l.energy = 4.6; l.angle = .009; l.color = (1, .96, .9); so = link(D.objects.new('sun', l))
    for f in range(-1, stage.N+2):
        v = sundir(f/30)
        so.rotation_euler = Vector(-v).to_track_quat('-Z', 'Y').to_euler(); so.keyframe_insert('rotation_euler', frame=f)
        for n in SUNS:
            for i in range(3): n.inputs[i].default_value = v[i]; n.inputs[i].keyframe_insert('default_value', frame=f)
    # the route: a thin line for everything flown, a hotter one just behind the plane
    n = 1800; pts = np.array([point(TOTAL*i/n) for i in range(n+1)])
    def line(name, m):
        cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(n); sp.points.foreach_set('co', np.c_[pts, np.ones(n+1)].astype(np.float32).ravel()); cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = 'SPLINE'; cu.materials.append(m); o = link(D.objects.new(name, cu)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return cu
    a = line('flown', glow('flown', srgb('#ff6a1f'), 2.6)); h = line('fresh', glow('fresh', srgb('#fff0d8'), 14.))
    jet = obj('jet', plane_mesh(), mat('jet', (.92, .93, .95), .3, Coat_Weight=.5, Emission_Color=(1, 1, 1, 1), Emission_Strength=.22)); jet.rotation_mode = 'QUATERNION'; jet.visible_shadow = False
    cam = D.cameras.new('cam'); cam.lens = 38; cam.clip_start = .01; o = link(D.objects.new('cam', cam)); s.camera = o; o.rotation_mode = 'QUATERNION'; from mathutils import Matrix; pq = pj = None
    for f in range(-1, stage.N+2):
        t = f/30; u = flown(t); p, aim, north, _ = view(t); dd = np.linalg.norm(p-point(u)); wid = .00125*max(.55, dd)
        for c, k_ in ((a, 1.), (h, 1.25)): c.bevel_depth = wid*k_; c.keyframe_insert('bevel_depth', frame=f); c.bevel_factor_end = u/TOTAL; c.keyframe_insert('bevel_factor_end', frame=f)
        fade = lerp(1, 0, ss(T1-.2, T1+1, t)); h.bevel_factor_start = max(0, u-.22*fade)/TOTAL; h.keyframe_insert('bevel_factor_start', frame=f)
        z = Vector(p-aim).normalized(); x = Vector(north).cross(z).normalized(); y = z.cross(x); r = Matrix((x, y, z)).transposed().to_quaternion()
        if pq and pq.dot(r) < 0: r.negate()
        pq = r; o.location = p; o.rotation_quaternion = r; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        q0, q1 = point(max(0, u-.012)), point(min(TOTAL, u+.012)); fw = Vector(q1-q0).normalized(); upv = Vector(point(u)).normalized(); sd = upv.cross(fw).normalized(); r = Matrix((fw, sd, fw.cross(sd))).transposed().to_quaternion()
        if pj and pj.dot(r) < 0: r.negate()
        pj = r if pj is None else pj.slerp(r, .28); jet.location = point(u)*1.0012; jet.rotation_quaternion = pj; z_ = .05*max(.6, dd)*ss(T0-.7, T0, t)*(1-ss(T1-.1, T1+.5, t)); jet.scale = (max(z_, 1e-5),)*3
        for k_ in ('location', 'rotation_quaternion', 'scale'): jet.keyframe_insert(k_, frame=f)
    # rings on the ground where the route lands
    for i, c in enumerate(P[:7]):
        m = glow(f'ring{i}', srgb('#fff0d8'), 9.); r = obj('ring', lathe('ring', [(1, 0), (1.16, 0)], 64), m); r.location = c*1.0035; r.rotation_euler = Vector(c).to_track_quat('Z', 'Y').to_euler(); dot = obj('dot', lathe('dot', [(0, 0), (.45, 0)], 32), m); dot.location = r.location; dot.rotation_euler = r.rotation_euler; r.visible_shadow = dot.visible_shadow = False; at = STOP[i]-(.5 if i == 0 else .1)
        def sz(t, c=c, at=at): return .0068*max(.55, np.linalg.norm(view(t)[0]-c))
        bake(r, lambda t: dict(scale=max(1e-5, sz(t)*spring(t-at, 1.6, 5)*1.15))); bake(dot, lambda t: dict(scale=max(1e-5, sz(t)*ss(at, at+.25, t))))

def track():
    """Where each city lands on screen, for the titles."""
    out = []; f_ = 38/36*1920
    for i in range(SEC*30):
        t = i/30; p, aim, north, _ = view(t); z = p-aim; z /= np.linalg.norm(z); x = np.cross(north, z); x /= np.linalg.norm(x); y = np.cross(z, x); row = []
        for c in P[:7]:
            r = c*1.0035-p; dz = -(r@z); vis = float(c@(p/np.linalg.norm(p))-1/np.linalg.norm(p)); row.append([round(960+f_*(r@x)/dz, 1), round(540-f_*(r@y)/dz, 1), round(vis, 3)] if dz > 0 else [0, 0, -1])
        out.append(dict(km=round(flown(t)*KM, 1), c=row))
    json.dump(dict(stops=[round(float(x), 3) for x in STOP], total=round(TOTAL*KM), names=[c[0] for c in CITIES], leg=[round(a*KM) for a in ANG], frames=out), open(f'{WORK}/route.json', 'w'))

if __name__ == '__main__':
    if sys.argv[1:2] == ['track']: track()
    else: run('route', build)
