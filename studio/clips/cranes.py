"""Cranes. Sixty folded birds, heading for the sun."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    s.cycles.samples = max(20, s.cycles.samples)
    sky([(-1, srgb('#f2b98f')), (-.05, srgb('#ffe1bd')), (.12, srgb('#ffc49a')), (.4, srgb('#ef7d6b')), (1, srgb('#8a2a4e'))], .62)
    d = Vector((-.04, 1, .20)).normalized()*300; o = obj('sun', lathe('sun', [(0, 0), (46, 0)], 128), glow('sun', srgb('#d81f1a'), .72), tuple(d)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    # cloud bands, cut like paper
    for k, (y, z, c) in enumerate(((150, -16, '#ffd9b4'), (115, -17, '#ffcba2'), (85, -17.5, '#ffb78f'), (60, -17.5, '#f79c80'), (42, -17, '#e87e6e'))):
        x = np.linspace(-170, 170, 700); a = np.abs(np.sin(x*.060*(1+.12*k)+k*2.1))**.55*(3.2+k*.35)+np.abs(np.sin(x*.135+k*1.3))**.6*1.7; v = [(p, y, z-40) for p in x]+[(p, y, z+q*(y/85)**.5) for p, q in zip(x, a)]; m = len(x); c_ = obj('cloud', mesh('c', v, [(i, i+1, i+1+m, i+m) for i in range(m-1)], False), glow('cloud', srgb(c), .62)); bake(c_, lambda t, k=k: dict(loc=(-t*(.25+.22*k), 0, 0)))
    pal = ['#ffffff', '#fff4e4', '#e5281f', '#f7c04a', '#1f4e8c', '#f29bb0', '#2f8f83']; body = {}; wing = {}
    for h in pal:
        m = mat('paper', srgb(h), .7, Subsurface_Weight=.15, Subsurface_Scale=.05); bump(m, noise_tex(m, 40, 3), .12, .004)
        if h in ('#e5281f', '#1f4e8c', '#2f8f83'):   # a washi pattern of overlapping waves
            c = node(m, 'TexCoord'); v = node(m, 'TexVoronoi', Scale=7., Randomness=0.); wire(m, c.outputs['Object'], v.inputs['Vector']); mu = node(m, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = 22; wire(m, v.outputs['Distance'], mu.inputs[0]); q = node(m, 'Math', operation='SINE'); wire(m, mu.outputs[0], q.inputs[0]); wire(m, ramp(m, q.outputs[0], [(.55, srgb(h)), (.62, srgb('#fff0dc'))]), bsdf(m).inputs['Base Color'])
        # flying along +y
        b = mesh('body', [(0, .42, .02), (0, -.42, .02), (.10, 0, -.02), (-.10, 0, -.02), (0, 0, .17), (0, 0, -.20), (0, 1.02, .50), (.028, .55, .10), (-.028, .55, .10), (0, 1.30, .40), (0, -1.18, .52), (.03, -.50, .08), (-.03, -.50, .08)], [(0, 2, 4), (0, 4, 3), (1, 4, 2), (1, 3, 4), (0, 5, 2), (0, 3, 5), (1, 2, 5), (1, 5, 3), (2, 7, 6, 4), (4, 6, 8, 3), (7, 0, 8, 6), (6, 9, 7), (6, 8, 9), (2, 4, 10, 11), (4, 3, 12, 10), (11, 10, 12, 1)], False); b.materials.append(m); body[h] = b
        w1 = mesh('wing', [(0, .44, 0), (0, -.44, 0), (.56, .30, .02), (.56, -.46, .02), (.3, 0, .025), (0, 0, .02)], [(0, 5, 4, 2), (5, 1, 3, 4), (4, 3, 2)], False); w1.materials.append(m); w2 = mesh('tip', [(0, .30, 0), (0, -.46, 0), (.58, -.34, 0), (.2, -.04, .02)], [(0, 3, 2), (3, 1, 2), (0, 1, 3)], False); w2.materials.append(m); wing[h] = (w1, w2)
    rng = np.random.default_rng(14); P = [(-1.5, 5.6, -.9, 0), (1.9, 7.2, .5, 2), (-3.1, 9.0, 1.2, 1), (.4, 10.5, -1.6, 3), (4.2, 11.5, -.7, 4)]
    while len(P) < 48: y = rng.uniform(9, 46); p = (rng.normal()*(1.6+y*.20), y, rng.normal(.2, 1)*(.7+y*.085), rng.choice(7, p=(.28, .22, .14, .12, .08, .08, .08))); P.append(p) if all(math.dist(p[:3], q[:3]) > 2.0 for q in P) else None
    for x, y, z, k in P:
        r = link(D.objects.new('crane', None)); h = pal[k]; obj('body', body[h]).parent = r; ph = rng.uniform(0, 6.28); w = rng.uniform(5.2, 6.8); v = rng.uniform(.75, 1.25); sw = rng.uniform(.2, .5)
        fl = lambda t, ph=ph, w=w: math.sin(w*t+ph)
        bake(r, lambda t, x=x, y=y, z=z, ph=ph, v=v, sw=sw, fl=fl, w=w: dict(loc=(x+sw*math.sin(t*.7+ph)+(t-4)*v*.95, y+(t-4)*v*.55, z+.25*math.sin(t*.9+ph)-.07*math.cos(w*t+ph)), rot=(.10+.05*fl(t), .16*math.sin(t*.7+ph+1.2), -1.05-.10*math.cos(t*.7+ph))))
        for sd in (1, -1):
            a = link(D.objects.new('sh', None)); a.parent = r; a.location = (sd*.06, 0, .10); a.scale = (sd, 1, 1); bake(a, lambda t, sd=sd, fl=fl: dict(rot=(0, -sd*(.22+.50*fl(t)), 0))); q = obj('w1', wing[h][0]); q.parent = a; e = link(D.objects.new('el', None)); e.parent = a; e.location = (.56, 0, .02); bake(e, lambda t, w=w, ph=ph: dict(rot=(0, -(.10+.42*math.sin(w*t+ph-.9)), 0))); obj('w2', wing[h][1]).parent = e
    sun((.35, .75, -.45), 1.5, srgb('#ffe6d0'), .1); sun((-.5, .75, -.55), 2.6, srgb('#fff0dc'), .03)
    move([(0, (-3.6, -.6, -.2), (-2.4, 20, 1.6)), (4, (0, .8, .2), (0, 22, 2.2)), (8, (3.8, 1.8, .9), (2.0, 24, 3.0))], 34, 2.8, lambda t: (lerp(-3, 3, t/8), 7.5, 0))

if __name__ == '__main__': run('cranes', build)
