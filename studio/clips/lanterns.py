"""Lanterns. A lake, a festival night, and two hundred paper lights going up."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    s.cycles.samples = max(32, s.cycles.samples)
    sky([(-1, srgb('#0b1026')), (0, srgb('#c4574a')), (.06, srgb('#7c3b63')), (.22, srgb('#25275c')), (1, srgb('#070b22'))], .55)
    rng = np.random.default_rng(3)
    # water
    wm = mat('water', (.004, .010, .022), .035, Specular_IOR_Level=.9, IOR=1.33); c = node(wm, 'TexCoord'); mp = node(wm, 'Mapping'); mp.inputs['Scale'].default_value = (1, .45, 1); n = node(wm, 'TexNoise', noise_dimensions='4D', Scale=1.5, Detail=4., Roughness=.5); wire(wm, c.outputs['Object'], mp.inputs[0]); wire(wm, mp.outputs[0], n.inputs['Vector'])
    for f in (-1, N+1): n.inputs['W'].default_value = f/FPS*.35; n.inputs['W'].keyframe_insert('default_value', frame=f)
    bump(wm, n.outputs[0], .22, .12); obj('water', mesh('w', [(-300, -30, 0), (300, -30, 0), (300, 600, 0), (-300, 600, 0)], [(0, 1, 2, 3)]), wm)
    for k, (y, h, col) in enumerate(((150, 20, '#2a1c3d'), (240, 36, '#4d2b50'), (360, 58, '#7a3f5c'))):
        x = np.linspace(-320, 320, 260); z = [max(.2, h*(.42+.9*noise.fractal(Vector((a*.012+k*9, 3.1*k, 0)), 1., 2., 6))) for a in x]; v = [(a, y, -1) for a in x]+[(a, y, b) for a, b in zip(x, z)]; m = len(x)
        obj('ridge', mesh('r', v, [(i, i+1, i+1+m, i+m) for i in range(m-1)], False), glow('ridge', srgb(col), .16))
    paper = mat('paper', srgb('#ffb25a'), .8); nt = paper.node_tree; c = node(paper, 'TexCoord'); sp = node(paper, 'SeparateXYZ'); wire(paper, c.outputs['Object'], sp.inputs[0]); cm = ramp(paper, sp.outputs['Z'], [(0, srgb('#ffe9a8')), (.35, srgb('#ff8a22')), (1, srgb('#d8431a'))])
    wire(paper, cm, bsdf(paper).inputs['Emission Color']); pw = ramp(paper, sp.outputs['Z'], [(0, (1, 1, 1)), (.45, (.34,)*3), (1, (.10,)*3)]); mu = node(paper, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = 4.6; wire(paper, pw, mu.inputs[0]); wire(paper, mu.outputs[0], bsdf(paper).inputs['Emission Strength'])
    wr = noise_tex(paper, 5, 4, .6, (1, 1, 2.6)); bump(paper, wr, .5, .05)
    body = lathe('lantern', smooth_prof([(.30, 0), (.36, .20), (.42, .55), (.43, .85), (.34, 1.05), (.16, 1.13), (0, 1.15)], 5), 28); body.materials.append(paper); hoop = lathe('hoop', [(.31, -.01), (.31, .02), (.29, .02), (.29, -.01), (.31, -.01)], 28); hoop.materials.append(mat('cane', srgb('#3a1c0c'), .7)); fl = lathe('flame', smooth_prof([(0, .0), (.05, .05), (.035, .13), (0, .22)], 5), 14); fl.materials.append(glow('flame', srgb('#ffd27a'), 60))
    P = [(-2.1, 5.2, 1.15, 0), (1.9, 6.4, 2.3, 0), (.2, 9, 1.5, 0), (-3.6, 9.5, 3.4, 0)]
    while len(P) < 210:
        y = 8+rng.random()**1.6*120; x = rng.uniform(-1, 1)*(4+y*.62); z = rng.uniform(.6, 1)*rng.uniform(.8, 5+y*.36); P.append((x, y, z, 1))
    for i, (x, y, z, k) in enumerate(P):
        ph = rng.uniform(0, 6.28, 3); v = rng.uniform(.16, .30)*(1+y*.012); o = link(D.objects.new('lamp', None))
        for me in (body, hoop, fl): q = obj('part', me); q.parent = o
        bake(o, lambda t, x=x, y=y, z=z, ph=ph, v=v: dict(loc=(x+.10*math.sin(t*.6+ph[0])+.05*t, y+.08*math.sin(t*.5+ph[1]), z+v*t), rot=(.05*math.sin(t*.9+ph[1]), .05*math.sin(t*.8+ph[2]), ph[0]+t*.12)))
        if y < 12:
            l = D.lights.new('p', 'POINT'); l.energy = 70; l.color = srgb('#ff9a40'); l.shadow_soft_size = .2; lo = link(D.objects.new('p', l)); lo.parent = o; lo.location = (0, 0, -.25)
    move([(0, (-.5, -1.2, 1.0), (-.3, 12, 2.4)), (4, (.1, .2, 1.25), (0, 12, 3.1)), (8, (.6, 1.4, 1.7), (.2, 12, 4.2))], 30, 2.2, lambda t: (0, 7.5+t*.3, 2))

if __name__ == '__main__': run('lanterns', build)
