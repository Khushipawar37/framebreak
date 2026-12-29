"""Room 7, Puff. Flat foil letters fill with air, one per beat, and the ball rides the bumps."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *
from mathutils import Matrix

WORD, HIT, X = 'PUFF', [1.5, 2.5, 3.5, 4.5], [-3.3, -1.0, 1.25, 3.2]

def puff(me):
    """Pillow height from a Poisson solve over the glyph: fat in the middle, tucked at the seam."""
    import cv2
    n = len(me.vertices); v = np.zeros(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); g = .02; lo = v[:, :2].min(0)-.1; wh = ((v[:, :2].max(0)+.1-lo)/g).astype(int)+1
    im = np.zeros((wh[1], wh[0]), np.uint8); fr = v[v[:, 2] > v[:, 2].max()*.8]; p = ((fr[:, :2]-lo)/g).round().astype(int); im[p[:, 1], p[:, 0]] = 1; im = cv2.morphologyEx(im, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    u = np.zeros(im.shape, np.float32); m = im > 0
    for _ in range(3500): u = (cv2.filter2D(u, -1, np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32)/4)+g*g/4)*m
    h = np.sqrt(np.maximum(u, 0))*1.55; h = cv2.GaussianBlur(h, (0, 0), 1.2)
    q = ((v[:, :2]-lo)/g).astype(np.float32); H = cv2.remap(h, q[:, 0], q[:, 1], cv2.INTER_LINEAR).ravel(); gx = cv2.remap(cv2.Sobel(h, cv2.CV_32F, 1, 0), q[:, 0], q[:, 1], cv2.INTER_LINEAR).ravel(); gy = cv2.remap(cv2.Sobel(h, cv2.CV_32F, 0, 1), q[:, 0], q[:, 1], cv2.INTER_LINEAR).ravel()
    edge = np.exp(-H/.10); crimp = np.array([noise.noise(Vector((a*7, b*7, 3))) for a, b in v[:, :2]])
    w = v.copy(); s = np.sign(v[:, 2]); w[:, 2] = v[:, 2]*.6+s*H*(1+.10*crimp*edge); l = np.maximum(np.hypot(gx, gy), 1e-3); fat = .055*np.exp(-H/.16); w[:, 0] -= gx/l*fat; w[:, 1] -= gy/l*fat
    me['full'] = w.astype(float).ravel().tolist(); return me

def key(o):
    w = np.array(o.data['full']).reshape(-1, 3); w = np.stack((w[:, 0], -w[:, 2], w[:, 1]), 1); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='full'); k.data.foreach_set('co', w.astype(np.float32).ravel()); del o.data['full']
    u = o.modifiers.new('s', 'CORRECTIVE_SMOOTH'); u.iterations = 3; u.use_only_smooth = True
def pos(t):
    pts = [(-.2, -4.6, 3.6)]+[(T, x, 2.30) for T, x in zip(HIT, X)]+[(8.6, 0, 3.0)]
    i = max(j for j in range(len(pts)) if pts[j][0] <= t); i = min(i, len(pts)-2); (a, x0, z0), (b, x1, z1) = pts[i], pts[i+1]; u = (t-a)/(b-a)
    if i == 0: return (lerp(x0, x1, u), 0, lerp(z0, z1, u*u))
    return (lerp(x0, x1, ss(0, 1, u) if i == 4 else u), 0, lerp(z0, z1, u)+4*(1.15 if i < 4 else .55)*u*(1-u))

def build(s):
    world(srgb('#d9c8ff'), .9); cyc(srgb('#58b4ff'), .5, y=7, z=-.9)
    foil = mat('foil', srgb('#ffd3ea'), .10, Metallic=1.); font = D.fonts.load(f'{WORK}/ArchivoBlack.ttf')
    for i, ch in enumerate(WORD):
        c = D.curves.new(ch, 'FONT'); c.body = ch; c.font = font; c.size = 3.1; c.extrude = .045; c.align_x = 'CENTER'; c.resolution_u = 8; t = link(D.objects.new('t', c))
        r = t.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .022; r.use_smooth_shade = True
        me = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(t)
        puff(me); me.transform(Matrix.Rotation(math.pi/2, 4, 'X')); o = obj(ch, me, foil, (X[i], 0, -.55)); key(o)
        k = me.shape_keys.key_blocks['full']; k.slider_max = 2
        for f in range(-1, N+2):
            t_ = f/FPS; k.value = max(0, spring(t_-HIT[i], 1.7, 4.2)); k.keyframe_insert('value', frame=f)
        def st(t, i=i):
            u = t-HIT[i]; w = math.exp(-3.2*u)*math.sin(11*u) if u > 0 else 0; q = 1+.07*w
            return dict(loc=(X[i], 0, -.55), rot=(.05*w, .05*math.sin(t*2.1+i)*ss(0, 1, u), 0), scale=(1/math.sqrt(q), 1, q))
        bake(o, st)
    bake(ball(), lambda t: dict(loc=pos(t), rot=(0, t*4, 0)))
    area((-5, -5, 6), (0, 0, .8), 3, 420, srgb('#fff1de')); area((6, -4, 4), (0, 0, .8), 2.5, 420, srgb('#ff6fb5')); area((0, 4, 7), (0, 0, 1), 5, 380, srgb('#8ea2ff')); area((0, -7, .2), (0, 0, .8), 2, 90, srgb('#7affd8'))
    camera([(0, (-3.6, -8.6, 1.6), (-3, 0, 1.6)), (1.8, (-2.8, -7.4, 1.4), (-2.0, 0, 1.1)), (4.6, (1.8, -7.9, 1.5), (.9, 0, .95)), (6.2, (.5, -8.6, 1.6), (0, 0, .8)), (8, (0, -9, 2.4), (0, 0, 1.9))], pos, 40, 3.2)

if __name__ == '__main__': run('puff', build)
