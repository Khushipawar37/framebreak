"""Lens. The eye of the camera, wide open, then not."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    s.cycles.samples = max(32, s.cycles.samples); s.cycles.max_bounces = 14; s.cycles.transmission_bounces = 14
    sky([(-1, (.006, .006, .008)), (.0, (.03, .03, .04)), (1, (.015, .016, .022))], 1)
    blk = mat('barrel', (.012, .012, .013), .34, Coat_Weight=.25); mt = mat('matte', (.006, .006, .006), .7); al = mat('alu', (.35, .35, .37), .24, Metallic=1.); red = mat('red', srgb('#e4241c'), .3, Coat_Weight=.5); wh = glow('ink', (.85, .85, .82), .5)
    root = link(D.objects.new('lens', None)); root.rotation_euler = (math.pi/2, 0, 0)   # the lens looks along -y
    def part(name, prof, m, n=192, bev=.012): o = obj(name, lathe(name, prof+[prof[0]], n), m); o.parent = root; b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'; return o
    part('rim', [(2.30, .30), (2.62, .30), (2.70, .22), (2.70, -.55), (2.30, -.55)], blk); part('ring', [(2.705, -.10), (2.725, -.10), (2.725, -.18), (2.705, -.18)], red); part('step1', [(1.98, .02), (2.30, .20), (2.30, -.3), (1.98, -.3)], mt); part('step2', [(1.72, -.20), (1.98, -.02), (1.98, -.7), (1.72, -.7)], blk); part('step3', [(1.45, -.55), (1.72, -.40), (1.72, -2.0), (1.45, -2.0)], mt); part('chrome', [(1.955, .035), (2.005, .045), (2.005, -.02), (1.955, -.02)], al)
    fo = part('focus', [(2.60, -.62), (2.86, -.62), (2.86, -1.75), (2.60, -1.75)], blk); part('body', [(2.4, -1.8), (2.72, -1.8), (2.72, -3.4), (2.4, -3.4)], blk)
    for i in range(72): a = i*math.tau/72; q = box('rib', (.10, .13, 1.0), blk, (2.88*math.cos(a), 2.88*math.sin(a), -1.18), .02); q.rotation_euler = (0, 0, a); q.parent = fo
    bake(fo, lambda t: dict(rot=(0, 0, .5*ss(1.0, 3.4, t))))
    for i, ch in enumerate('FRAMEBREAK  50mm  1:1.4  MADE IN CODE'):
        a = math.pi*.96-i*.122; o = text(ch, .19, wh, (2.14*math.cos(a), 2.14*math.sin(a), .125), (0, 0, a-math.pi/2), .001); o.parent = root; o.rotation_euler = (0, 0, a-math.pi/2); o.location.z = .135
    # coated glass: each element tints its own reflection
    def glass(R_, z, sag, th, tint, k):
        a = np.linspace(0, 1, 40); f = [(R_*x, z+sag*(1-x*x)) for x in a[::-1]]; b = [(R_*x, z-th+(-sag*.35)*(1-x*x)) for x in a]; me = lathe('glass', [(max(1e-3, r), q) for r, q in f]+[(max(1e-3, r), q) for r, q in b]+[f[0]], 160)
        m = mat('glass', (1, 1, 1), 0., Transmission_Weight=1., IOR=1.5); nt = m.node_tree; out = nt.nodes['Material Output']; tr = node(m, 'BsdfTransparent'); gl = node(m, 'BsdfGlossy', Roughness=.0); gl.inputs[0].default_value = (*tint, 1); fr = node(m, 'Fresnel', IOR=1.7); mu = node(m, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = k; wire(m, fr.outputs[0], mu.inputs[0]); x = node(m, 'MixShader'); wire(m, mu.outputs[0], x.inputs[0]); wire(m, tr.outputs[0], x.inputs[1]); wire(m, gl.outputs[0], x.inputs[2]); wire(m, x.outputs[0], out.inputs['Surface']); o = obj('glass', me, m); o.parent = root
    s.cycles.transparent_max_bounces = 24
    glass(1.95, -.05, .42, .10, srgb('#8a5cff'), 2.2); glass(1.70, -.62, .22, .10, srgb('#38d0ff'), 1.8); glass(1.45, -1.05, -.25, .08, srgb('#ff7a3c'), 1.6); glass(1.40, -2.25, .30, .10, srgb('#4cff9a'), 1.8); glass(1.35, -2.9, -.2, .1, srgb('#ff4f9a'), 1.6)
    # nine curved blades, pivoting together
    B = 9; Rp = 1.62; bl = mat('blade', (.30, .30, .33), .28, Metallic=.9, Anisotropic=.6); import bmesh
    arc = [(-.05+Rp*math.cos(q), Rp*math.sin(q)) for q in np.linspace(math.pi*.98, math.pi*.98+1.75, 30)]; inn = [(x, y) for x, y in arc]; outr = [(x*1.0+0, y) for x, y in arc]
    c1 = [(1.46*math.cos(q), 1.46*math.sin(q)) for q in np.linspace(0, 1.95, 30)]; c2 = [(.62+1.36*math.cos(q), -.0+1.36*math.sin(q)) for q in np.linspace(.0, 1.95, 30)]
    for i in range(B):
        a = i*math.tau/B; pv = link(D.objects.new('pv', None)); pv.parent = root; pv.location = (Rp*math.cos(a), Rp*math.sin(a), -1.62-.004*i); pv.rotation_euler = (0, 0, a)
        # a straight-edged leaf hinged at the rim; swinging it moves its inner edge toward the centre
        K = 26; x = np.linspace(0, 1, K); inner = [(-.02-.10*math.sin(math.pi*u), -2.55*u+.25) for u in x]; outer = [(1.05*math.sin(math.pi*min(1, u*1.02))**.6+.04, -2.55*u+.25) for u in x]; v = inner+outer[::-1]; me = D.meshes.new('leaf'); me.from_pydata([(p, q, 0) for p, q in v], [], [(j, j+1, 2*K-2-j, 2*K-1-j) for j in range(K-1)]); o = obj('leaf', me, bl); o.parent = pv; so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; o.rotation_euler = (0, .012, 0)
        ap = lambda t: 1-.86*(ss(1.6, 2.1, t)-ss(2.5, 2.9, t))-.62*ss(3.5, 4.0, t)-.28*ss(4.5, 4.9, t)+.86*ss(6.3, 6.7, t)
        def st(t, ap=ap): r = .05+1.55*(1-ap(t))**.6; return dict(rot=(0, 0, -math.asin(max(-1, min(1, r/Rp))) ))
        bake(o, lambda t, st=st: dict(rot=(0, .012, st(t)['rot'][2])))
    sg = mat('scene', (0, 0, 0), 1); c = node(sg, 'TexCoord'); sx = node(sg, 'SeparateXYZ'); wire(sg, c.outputs['Generated'], sx.inputs[0]); wire(sg, ramp(sg, sx.outputs['Y'], [(.1, srgb('#1b2f6b')), (.42, srgb('#b8447a')), (.52, srgb('#ffd08a')), (.62, srgb('#ff8a4a')), (.95, srgb('#274b9c'))]), bsdf(sg).inputs['Emission Color']); bsdf(sg).inputs['Emission Strength'].default_value = .9
    sen = obj('scene', lathe('scene', [(2.3, -3.5), (0, -3.5)], 96), sg); sen.parent = root; bk = obj('back', pill('back', 2.7, -3.8, -3.6, .02, 96), mt); bk.parent = root
    for i in range(5):   # small lamps hidden behind the front ring, so the iris reads
        a = i*math.tau/5+.4; l = area((1.55*math.cos(a), 1.55*math.sin(a), -.72), (0, 0, -1.62), .3, 55, srgb(('#ffd0a0', '#9ec0ff')[i % 2])); l.parent = root
    def soft(loc, sz, p, c): l = area(loc, (0, 0, 0), sz, p, c); return l
    for i, (x, z, c, p, sz) in enumerate(((-3.4, 4.2, '#fff0dd', 420, 1.3), (4.4, 2.6, '#9fc2ff', 330, 1.0), (.6, -5, '#ffb27a', 170, 1.0), (-5, -1.4, '#c79bff', 170, .8))): l = soft((x, -6.5, z), sz, p, srgb(c)); bake(l, lambda t, x=x, z=z, i=i: dict(loc=(x+1.8*math.sin(t*.5+i), -6.5, z+.8*math.cos(t*.45+i))))
    area((0, 3, 6), (0, 1, 0), 2, 300, srgb('#cfe0ff')); area((-6, 2, 0), (0, 1, 0), 2, 200, srgb('#ffd8b8'))
    move([(0, (-3.6, -7.6, 2.0), (0, .2, 0)), (3, (-1.2, -6.4, .9), (0, .4, 0)), (6, (.5, -3.9, .3), (0, .8, 0)), (8, (.05, -1.5, .03), (0, 2.4, 0))], 45, 2.4, lambda t: (0, lerp(-.1, 1.4, ss(1, 4, t)), 0))

if __name__ == '__main__': run('lens', build)
