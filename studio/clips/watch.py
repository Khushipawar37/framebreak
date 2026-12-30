"""Watch. Inside the case, everything is already moving."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def gear(name, teeth, r, th, m, hub=.16, spokes=5, depth=None):
    import bmesh
    d = depth or .16*math.tau*r/teeth*2.2; n = teeth*8; out = []
    for i in range(n): u = (i % 8)/8; a = math.tau*i/n; k = ss(.05, .30, u)*(1-ss(.62, .88, u)); out.append(((r-d/2+d*k)*math.cos(a), (r-d/2+d*k)*math.sin(a)))
    ri = r-d*1.5-.05*r; ro_in = hub*r+.03; b = bmesh.new(); rings = [[b.verts.new((x, y, z)) for x, y in out] for z in (0, th)]; inn = [[b.verts.new((ri*math.cos(math.tau*i/n), ri*math.sin(math.tau*i/n), z)) for i in range(n)] for z in (0, th)]
    for i in range(n): j = (i+1) % n; b.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])); b.faces.new((rings[1][i], rings[1][j], inn[1][j], inn[1][i])); b.faces.new((inn[0][i], inn[0][j], rings[0][j], rings[0][i])); b.faces.new((inn[1][i], inn[1][j], inn[0][j], inn[0][i]))
    me = D.meshes.new(name); b.to_mesh(me); b.free(); o = obj(name, me, m); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .008; bv.segments = 2; bv.limit_method = 'ANGLE'
    if spokes:
        for i in range(spokes): a = math.tau*i/spokes; q = box('spoke', (ri-ro_in+.06, .10*r+.02, th*.8), m, ((ri+ro_in)/2*math.cos(a), (ri+ro_in)/2*math.sin(a), th/2), .008); q.rotation_euler = (0, 0, a); q.parent = o
    else: obj('web', pill('web', ri+.01, th*.15, th*.8, .01, 96), m).parent = o
    obj('hub', pill('hub', hub*r+.04, -.02, th*1.5, .012, 48), m).parent = o; return o
def build(s):
    s.cycles.samples = max(26, s.cycles.samples)
    sky([(-1, (.01, .008, .008)), (0, (.10, .085, .07)), (.35, (.55, .5, .45)), (.5, (.08, .08, .10)), (1, (.5, .52, .6))], .55)
    gold = mat('gold', srgb('#e2b064'), .22, Metallic=1.); steel = mat('steel', (.62, .63, .66), .22, Metallic=1.); blue = mat('blued', srgb('#16309a'), .16, Metallic=1.); ruby = mat('ruby', srgb('#d3103f'), .03, Transmission_Weight=.75, IOR=1.76, Coat_Weight=1.); plate = mat('plate', (.50, .50, .52), .34, Metallic=1.); rose = mat('rose', srgb('#d98a68'), .24, Metallic=1.)
    for m in (gold, rose, steel): tg = node(m, 'Tangent', direction_type='RADIAL', axis='Z'); wire(m, tg.outputs[0], bsdf(m).inputs['Tangent']); bsdf(m).inputs['Anisotropic'].default_value = .55
    # perlage: overlapping engine-turned spots on the base plate
    c = node(plate, 'TexCoord'); v = node(plate, 'TexVoronoi', Scale=3.4, Randomness=.0); wire(plate, c.outputs['Object'], v.inputs['Vector']); w = node(plate, 'Math', operation='SINE'); mu = node(plate, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = 130; wire(plate, v.outputs['Distance'], mu.inputs[0]); wire(plate, mu.outputs[0], w.inputs[0]); bump(plate, w.outputs[0], .10, .01)
    obj('base', pill('base', 6.2, -.5, -.02, .05, 160), plate); obj('case', lathe('case', [(6.2, -.5), (6.2, .6), (6.45, .85), (7.2, .85), (7.5, .5), (7.5, -.6)], 160), rose)
    def jewel(x, y, z, r=.12): obj('set', lathe('set', [(r*1.7, z-.04), (r*1.7, z+.02), (r*1.45, z+.035), (r*1.15, z), (r*1.1, z-.03)], 40), gold, (x, y, 0)); obj('jewel', lathe('jewel', smooth_prof([(r*1.12, z-.03), (r*1.0, z+.03), (r*.55, z+.045), (r*.22, z+.01), (0, z)], 5), 40), ruby, (x, y, 0))
    def screw(x, y, z, a, r=.15): o = obj('screw', pill('screw', r, z-.05, z+.05, .02, 40), blue, (x, y, 0)); q = box('slot', (r*1.7, .035, .03), mat('slot', (.01, .01, .02), .5), (x, y, z+.042), .004); q.rotation_euler = (0, 0, a)
    # going train: meshing pairs turn in ratio, in steps of the balance
    beat = lambda t: math.floor(t*4)/4+.25*spring((t*4 % 1)*.25, 9, 38)
    T = [(gold, 72, 2.1, .16, (-2.3, .9, .10), 1, 5), (steel, 18, .56, .30, (0.28, .15, .10), -4, 0), (gold, 60, 1.62, .13, (.28, .15, .42), -4, 5), (steel, 15, .45, .26, (1.55, -1.45, .42), 16, 0), (rose, 48, 1.15, .11, (1.55, -1.45, .72), 16, 4), (gold, 96, 2.9, .15, (-1.4, -4.1, .02), -.75, 6)]
    for m, n, r, th, p, k, sp in T: g = gear('gear', n, r, th, m, .14, sp); g.location = p; bake(g, lambda t, k=k: dict(rot=(0, 0, .075*k*beat(t)+.1)))
    # balance wheel and breathing hairspring
    bx, by = 1.6, 2.5; bal = link(D.objects.new('balance', None)); bal.location = (bx, by, .62); rim = obj('rim', lathe('rim', [(1.72, 0), (1.72, .16), (1.52, .16), (1.52, 0), (1.72, 0)], 128), gold); rim.parent = bal; bw = rim.modifiers.new('b', 'BEVEL'); bw.width = .015; bw.limit_method = 'ANGLE'
    for i in range(3): a = i*math.tau/3; q = box('arm', (1.55, .13, .09), gold, (.78*math.cos(a), .78*math.sin(a), .07), .015); q.rotation_euler = (0, 0, a); q.parent = bal
    for i in range(12): a = i*math.tau/12+.2; q = obj('scr', pill('scr', .075, 0, .14, .015, 24), rose, (1.71*math.cos(a), 1.71*math.sin(a), .08)); q.rotation_euler = (0, math.pi/2, a); q.parent = bal
    swing = lambda t: 2.4*math.sin(math.tau*2*t); bake(bal, lambda t: dict(rot=(0, 0, swing(t))))
    c = D.curves.new('spring', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .011; c.bevel_resolution = 3; sp = c.splines.new('POLY'); K = 620; sp.points.add(K-1); c.materials.append(blue); so = link(D.objects.new('spring', c)); so.location = (bx, by, .92); G['spring'] = (sp, K, swing)
    obj('staff', pill('staff', .07, .3, 1.32, .02, 32), steel, (bx, by, 0))
    # bridges
    def bridge(pts, z, w=.62):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): L = math.hypot(x1-x0, y1-y0); q = box('bridge', (L+w, w, .16), plate2, ((x0+x1)/2, (y0+y1)/2, z), .06, 4); q.rotation_euler = (0, 0, math.atan2(y1-y0, x1-x0))
    plate2 = mat('bridge', (.60, .58, .56), .26, Metallic=1.); wv = node(plate2, 'TexWave', Scale=1.1, bands_direction='X', wave_profile='SAW'); c = node(plate2, 'TexCoord'); wire(plate2, c.outputs['Generated'], wv.inputs['Vector']); bump(plate2, wv.outputs[0], .10, .02)
    bridge([(bx, by), (4.6, 3.4)], 1.30, .50); jewel(bx, by, 1.40, .15); screw(4.55, 3.38, 1.40, .5); bridge([(-3.6, 3.2), (-2.3, .9)], .52, .55); jewel(-2.3, .9, .62); screw(-3.55, 3.1, .62, 1.1); bridge([(.28, .15), (1.55, -1.45), (3.7, -2.7)], 1.06, .46); jewel(.28, .15, 1.16); jewel(1.55, -1.45, 1.16); screw(3.65, -2.66, 1.16, .2)
    for a in (.4, 1.9, 3.5, 5.1): screw(5.6*math.cos(a), 5.6*math.sin(a), .02, a*2)
    area((-5, 4, 6), (0, 0, 0), 2.4, 420, srgb('#fff0dc')); area((6, -3, 4), (0, 0, 0), 1.6, 240, srgb('#ffc48a')); area((2, 8, 3), (0, 0, 0), 1.6, 220, srgb('#9cc4ff'))
    move([(0, (-3.6, -3.4, 2.2), (-1.6, .5, .3)), (3, (-.8, -2.4, 2.0), (.6, .9, .6)), (5.4, (2.0, -.8, 2.6), (1.6, 2.2, .8)), (8, (1.2, -6.4, 7.4), (.2, .1, .3))], 45, 1.1, lambda t: tuple(np.array((-1.4, .4, .3))*(1-ss(0, 3, t))+np.array((1.6, 2.0, .8))*ss(0, 3, t)*(1-ss(5.6, 7.6, t))+np.array((.4, .3, .5))*ss(5.6, 7.6, t)))
G = {}
def update(t):
    sp, K, swing = G['spring']; q = np.linspace(0, 1, K); a = q*math.tau*9+swing(t)*(1-q); r = .16+1.12*q**(1+.10*math.sin(math.tau*2*t)); sp.points.foreach_set('co', np.stack((r*np.cos(a), r*np.sin(a), 0*q, 0*q+1), 1).astype(np.float32).ravel()); sp.id_data.update_tag()

if __name__ == '__main__': run('watch', build, update)
