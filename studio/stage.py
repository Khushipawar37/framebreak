"""The shared stage: one red ball, one camera, soft light, path-traced with Cycles.

Every room is 8 s at 30 fps. It opens with the lens against the ball and closes
the same way, so any room cuts into any other without a visible join.
"""
import bpy, math, os, subprocess, sys
import numpy as np
from mathutils import Vector, noise

FPS, N = 30, 240
WORK = os.environ.get('FB_WORK', os.path.expanduser('~/.cache/framebreak'))
RED = (.80, .028, .018)
R = .5  # ball radius
D = bpy.data

def ss(a, b, x): x = min(1, max(0, (x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a, b, t): return a+(b-a)*t
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)
def spring(t, f=2.2, d=4.5): return 1-math.exp(-d*t)*math.cos(2*math.pi*f*t) if t > 0 else 0

def reset(samples=40, scale=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render; c = s.cycles
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, scale
    r.fps = FPS; s.frame_start, s.frame_end = 0, N-1
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True
    c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.blur_glossy = .5
    r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .5
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    return s

def length(seconds):
    """Films that need more than eight seconds say so first thing in build()."""
    global N; N = round(seconds*FPS); bpy.context.scene.frame_end = N-1

def link(o): bpy.context.scene.collection.objects.link(o); return o

def mat(name, color, rough=.45, **k):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    for key, v in k.items(): b.inputs[key.replace('_', ' ')].default_value = v
    return m

def mesh(name, verts, faces, smooth=True):
    m = D.meshes.new(name); m.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if smooth: m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    m.update(); return m

def lathe(name, prof, n=48):
    """Spin a (radius, z) profile around z. Ends on the axis are closed."""
    v = []; f = []; rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([len(v)]); v.append((0, 0, z))
        else: rings.append(list(range(len(v), len(v)+n))); v += [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for i in range(n)]
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i+1) % n
            if len(a) == 1: f.append((a[0], b[j], b[i]))
            elif len(b) == 1: f.append((a[i], a[j], b[0]))
            else: f.append((a[i], a[j], b[j], b[i]))
    return mesh(name, v, f)

def pill(name, r, z0, z1, bev, n=32):
    a = [math.pi/2*i/8 for i in range(9)]
    return lathe(name, [(0, z0)]+[(r-bev+bev*math.sin(q), z0+bev-bev*math.cos(q)) for q in a]+[(r-bev+bev*math.cos(q), z1-bev+bev*math.sin(q)) for q in a]+[(0, z1)], n)

def obj(name, me, m=None, loc=(0, 0, 0)):
    o = link(D.objects.new(name, me)); o.location = loc
    if m and not me.materials: me.materials.append(m)
    return o

def ball(m=None, r=R, seg=96):
    p = [(r*math.sin(math.pi*i/(seg//2)) if 0 < i < seg//2 else 0, -r*math.cos(math.pi*i/(seg//2))) for i in range(seg//2+1)]
    return obj('ball', lathe('ball', p, seg), m or mat('ball', RED, .28, Coat_Weight=.6, Coat_Roughness=.08))

def bake(o, fn, blur=True):
    """fn(t seconds) -> dict(loc=, rot=, scale=); keyed on every frame, with one either side for motion blur."""
    for f in range(-1, N+2):
        for k, v in fn(f/FPS).items():
            p = {'loc': 'location', 'rot': 'rotation_euler', 'scale': 'scale'}[k]
            setattr(o, p, (v, v, v) if k == 'scale' and np.isscalar(v) else v); o.keyframe_insert(p, frame=f)

def area(loc, to, size, power, color=(1, 1, 1), spread=180):
    l = D.lights.new('area', 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = color; l.spread = math.radians(spread)
    o = link(D.objects.new('area', l)); o.location = loc; o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def world(color, strength=1.):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']
    b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = strength

def cyc(color, rough=.6, y=9, z=0, r=4, w=60, front=-30, h=26):
    """A studio sweep: floor curving up into the back wall."""
    p = [(front, z)]+[(y-r+r*math.sin(a), z+r-r*math.cos(a)) for a in np.linspace(0, math.pi/2, 24)]+[(y, z+h)]
    v = [(x, q, s) for q, s in p for x in (-w, w)]
    return obj('cyc', mesh('cyc', v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(p)-1)]), mat('cyc', color, rough))

def camera(keys, ballpos, lens=50, fstop=None, focus=None, aim0=(.25, -1, .35), aim1=None, wob=.0, dive=True):
    """keys: [(t, position, target)], splined. The first and last 0.8 s dive to and from the ball."""
    c = D.cameras.new('cam'); c.lens = lens; c.clip_start = .005; o = link(D.objects.new('cam', c)); bpy.context.scene.camera = o
    T = [k[0] for k in keys]; from_ = [np.array(k[1], float) for k in keys]; to_ = [np.array(k[2], float) for k in keys]
    def sp(P, t):
        if t <= T[0]: return P[0]
        if t >= T[-1]: return P[-1]
        i = max(j for j in range(len(T)) if T[j] <= t); u = (t-T[i])/(T[i+1]-T[i]); h = T[i+1]-T[i]
        m0 = (P[i+1]-P[i-1])/(T[i+1]-T[i-1]) if i else 0*P[0]; m1 = (P[i+2]-P[i])/(T[i+2]-T[i]) if i+2 < len(T) else 0*P[0]
        return (2*u**3-3*u*u+1)*P[i]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*P[i+1]+(u**3-u*u)*h*m1
    L = N/FPS; A0 = np.array(Vector(aim0).normalized()); A1 = np.array(Vector(aim1 or aim0).normalized())
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    prev = None
    for f in range(-1, N+2):
        t = f/FPS; p = sp(from_, t); q = sp(to_, t); b = np.array(ballpos(min(L, max(0, t))), float)
        for k, a in ((1-ss(0, .95, t), A0), (ss(L-.95, L-1/FPS, t), A1)) if dive else ():
            k = k**1.4 if k < 1 else 1
            if k > 0:  # move along the line of sight in log distance, so the dive feels constant
                d = np.linalg.norm(p-b); dist = math.exp(lerp(math.log(d), math.log(R*1.13), k)); w = (p-b)/d*(1-k)+a*k; w /= np.linalg.norm(w)
                p = b+w*dist; q = lerp(q, b, min(1, k*1.6))
        if wob: p = p+wob*np.array([math.sin(t*1.1), 0, math.sin(t*1.7+1)])
        o.location = p; e = (Vector(q)-Vector(p)).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev else (Vector(q)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        prev = e; o.rotation_euler = e; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        if fstop:
            c.dof.focus_distance = max(.06, np.linalg.norm(np.array(focus(t) if focus else b)-p)-R*.8); c.dof.keyframe_insert('focus_distance', frame=f)
    return o

def run(name, build, update=None):
    """python rooms/x.py still 0,60,120 [scale samples]  |  python rooms/x.py film [first last]"""
    a = sys.argv[1:] or ['still', '60']; still = a[0] == 'still'
    s = reset(int(a[3]) if still and len(a) > 3 else 18, int(a[2]) if still and len(a) > 2 else 100); build(s)
    if os.environ.get('FB_CLAY'):  # the bare model, for the comparison on the site
        bpy.context.view_layer.material_override = mat('clay', (.55, .55, .56), .7); s.world.node_tree.nodes['Background'].inputs[0].default_value = (.8, .8, .8, 1)
        for l in D.lights: l.color = (1, 1, 1)
    out = f'{WORK}/{"stills" if still else "frames"}/{name}'; os.makedirs(out, exist_ok=True)
    fr = [int(x) for x in a[1].split(',')] if still else range(int(a[1]) if len(a) > 1 else 0, (int(a[2]) if len(a) > 2 else N-1)+1)
    import time; t0 = time.time(); n = 0
    for f in fr:
        p = f'{out}/{f:04d}.png'
        if not still and os.path.exists(p) and os.path.getsize(p) > 9999: continue
        s.frame_set(f)
        if update: update(f/FPS)
        s.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
    print(f'{name}: {n} frames, {(time.time()-t0)/max(n, 1):.2f} s each', flush=True)
