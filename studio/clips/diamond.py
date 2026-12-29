"""Diamond. Cut stones falling through hard light, slowed almost to a stop."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def brilliant():
    import bmesh
    p = []; ring = lambda r, z, n, o: [(r*math.cos(math.tau*(i+o)/n), r*math.sin(math.tau*(i+o)/n), z) for i in range(n)]
    p += ring(.56, .33, 8, 0)+ring(.80, .20, 8, .5)+ring(1, .02, 16, 0)+ring(1, -.02, 16, 0)+ring(.42, -.52, 8, .5)+[(0, 0, -.87)]
    b = bmesh.new(); [b.verts.new(v) for v in p]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=.004, verts=b.verts, edges=b.edges); m = D.meshes.new('gem'); b.to_mesh(m); b.free(); return m

def build(s):
    s.cycles.samples = max(40, s.cycles.samples); s.cycles.max_bounces = 16; s.cycles.transmission_bounces = 16; s.cycles.sample_clamp_indirect = 12
    sky([(-1, (.0, .0, .002)), (-.2, (.004, .006, .012)), (.15, (.03, .04, .07)), (.3, (.002, .003, .006)), (1, (.01, .01, .02))], 1)
    # the stones see a room of light panels; the camera only sees the dark
    w = s.world; bg = w.node_tree.nodes['Background']; lk = bg.inputs[0].links[0].from_socket; c = node(w, 'TexCoord'); vo = node(w, 'TexVoronoi', Scale=3.1, distance='CHEBYCHEV'); wire(w, c.outputs['Generated'], vo.inputs['Vector']); pn = ramp(w, vo.outputs['Color'], [(.52, (.012, .016, .03)), (.56, (1.6, 1.7, 2.0)), (.72, (.03, .035, .05)), (.80, (3.4, 3.1, 2.7))]); lp_ = node(w, 'LightPath'); mx = node(w, 'MixRGB'); wire(w, lp_.outputs['Is Camera Ray'], mx.inputs[0]); wire(w, pn, mx.inputs[1]); wire(w, lk, mx.inputs[2]); wire(w, mx.outputs[0], bg.inputs[0])
    g = mat('gem', (1, 1, 1), 0., Transmission_Weight=1., IOR=2.417); me = brilliant(); me.materials.append(g)
    # dispersion: the three primaries bend by slightly different amounts
    nt = g.node_tree; out = nt.nodes['Material Output']; add = None
    for ior, c in ((2.36, (1, .06, .03)), (2.417, (.0, .90, .05)), (2.50, (.0, .04, .92))):
        r = node(g, 'BsdfGlass', IOR=ior, Roughness=0.); r.inputs['Color'].default_value = (*c, 1)
        if add is None: add = r.outputs[0]
        else: q = node(g, 'AddShader'); wire(g, add, q.inputs[0]); wire(g, r.outputs[0], q.inputs[1]); add = q.outputs[0]
    wire(g, add, out.inputs['Surface'])
    hero = obj('hero', me); hero.scale = (1.02,)*3
    bake(hero, lambda t: dict(loc=(0, 0, .25-.06*t), rot=(1.0+.10*math.sin(t*.7), .30+.07*t, t*.42)))
    rng = np.random.default_rng(5)
    for i in range(46):
        r = rng.uniform(1.9, 6.5); a = rng.uniform(0, math.tau); x, y, z0 = r*math.cos(a), r*math.sin(a)*1.3+1.5, rng.uniform(-4, 6.5); sc = rng.uniform(.10, .36); w = rng.normal(size=3)*.7; r0 = rng.uniform(0, 6, 3); v = rng.uniform(.25, .5)
        if y < -4.2: y += 5
        bake(obj('gem', me), lambda t, x=x, y=y, z0=z0, sc=sc, w=w, r0=r0, v=v: dict(loc=(x, y, z0-v*t), rot=tuple(r0+w*t), scale=sc))
    for i in range(11):
        a = i*math.tau/11; k = i % 3; area((6*math.cos(a), 6*math.sin(a), 3.6*math.sin(i*2.4)), (0, 0, 0), .55 if k else 1.1, 420 if k else 700, ((1, 1, 1), srgb('#bcd4ff'), srgb('#ffe2c2'))[k])
    move([(0, (-1.6, -6.2, .9), (0, 0, .2)), (4, (.2, -5.4, .5), (0, 0, .05)), (8, (1.7, -5.7, 1.2), (0, 0, -.2))], 52, 1.4, lambda t: (0, -.9, .1))

if __name__ == '__main__': run('diamond', build)
