"""Room 5, Slice. Thirteen cuts, and the ball turns out to have layers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

C = (0, 0, 1.75); A, B, n = 1.35, 6.3, 13
SHELL = [(.500, None), (.462, '#fff1d6'), (.395, '#ffb52e'), (.315, '#ff5c8d'), (.225, '#2ec4b6'), (.135, '#fff1d6'), (.062, '#e0241b')]
def pos(t): return C
def grow(t): return 1+1.0*(ss(.7, 1.5, t)-ss(6.4, 7.2, t))

def slab(z0, z1):
    prof = []; idx = []
    def cap(z, out):
        ring = [(math.sqrt(max(0, r*r-z*z)), j) for j, (r, _) in enumerate(SHELL) if r > abs(z)+1e-4]
        pts = [(r, z) for r, _ in ring]; ids = [j for _, j in ring]
        if len(pts) < 1: return [(0, z)], []
        return pts+[(0, z)], ids            # outside in; band k lies between ring k and k+1
    p0, i0 = cap(z0, 0); p1, i1 = cap(z1, 1)
    side = [(math.sqrt(max(1e-9, .25-z*z)), z) for z in np.linspace(z0, z1, 9)]
    pr = p0[::-1]+side[1:-1]+p1; ids = i0[::-1]+[0]*(len(side)-1 if i0 and i1 else len(side)-1)+i1
    me = lathe('slab', pr, 128); per = 128
    mi = [ids[min(k//per, len(ids)-1)] for k in range(len(me.polygons))]
    me.polygons.foreach_set('material_index', mi)
    me.polygons.foreach_set('use_smooth', [ids[min(k//per, len(ids)-1)] == 0 and len(i0) <= k//per < len(i0)+len(side)-1 for k in range(len(me.polygons))]); return me

def build(s):
    world(srgb('#fff3e0'), .5); cyc(srgb('#f1dfc0'), .6, y=8)
    ms = [mat('skin', RED, .28, Coat_Weight=.6, Coat_Roughness=.08)]+[mat(h, srgb(h), .38, Subsurface_Weight=.15, Subsurface_Scale=.05) for _, h in SHELL[1:]]
    root = link(D.objects.new('root', None)); zs = np.linspace(-R, R, n+1)
    bake(root, lambda t: dict(loc=C, scale=grow(t), rot=(.42*(ss(1.3, 2.4, t)-ss(5.6, 6.5, t)), .30*math.sin(t*.8)*(ss(1.3, 2.2, t)-ss(5.6, 6.4, t)), 2*math.pi*ss(1, 7, t))))
    for i in range(n):
        o = obj('slab', slab(max(zs[i], -.4999), min(zs[i+1], .4999))); o.parent = root; k = i-(n-1)/2
        for m in ms: o.data.materials.append(m)
        def st(t, k=k, i=i):
            g = spring(t-A-abs(k)*.03, 1.5, 4.5)*(1-ss(B-.35, B, t)) if t > A else 0
            w = ss(2.2, 3.2, t)*(1-ss(5.0, 5.9, t)); ph = t*math.pi-k*.55
            return dict(loc=(w*.30*math.sin(ph), w*.30*math.cos(ph), k*.085*g), rot=(0, 0, w*k*.25))
        bake(o, st)
    area((-4, -4, 7), (0, 0, 1.5), 3, 420, srgb('#fff2e0')); area((5, 0, 3), (0, 0, 1.5), 2.5, 300, srgb('#ff9ad0')); area((0, 6, 5), (0, 0, 1.5), 3, 300, srgb('#ffe3b0'))
    camera([(0, (-1, -7.4, 2.4), (0, 0, 1.5)), (3, (-2.2, -7.9, 6.7), (0, 0, 2.0)), (5.2, (2.2, -8.2, 6.3), (0, 0, 2.0)), (8, (.6, -7.4, 2.2), (0, 0, 1.5))], pos, 48, 2.8)
    # the ball grows for the cut, so the dive distance is measured at its true size again by the end

if __name__ == '__main__': run('slice', build)
