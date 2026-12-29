"""Room 6, Stairs. One step per beat, down a staircase with no bottom."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

BEAT, DA, DZ, RAD = .5, math.radians(30), .42, 2.35
def ang(t): return -math.pi/2+t/BEAT*DA
def pos(t):
    k = t/BEAT; i = math.floor(k); u = k-i; a = ang(t); return (RAD*math.cos(a), RAD*math.sin(a), -i*DZ+R-DZ*u*u*.55-DZ*u*.45+4*.62*u*(1-u))

def wedge(a=DA, r0=.55, r1=3.35, h=.34, bev=.035):
    q = np.linspace(-a/2+.012, a/2-.012, 14); out = [(r1*math.cos(x), r1*math.sin(x)) for x in q]+[(r0*math.cos(x), r0*math.sin(x)) for x in q[::-1]]; m = len(out)
    me = mesh('step', [(x, y, 0) for x, y in out]+[(x, y, -h) for x, y in out], [tuple(range(m)), tuple(range(2*m-1, m-1, -1))]+[(i, i+m, (i+1) % m+m, (i+1) % m) for i in range(m)], False); return me

def build(s):
    world(srgb('#bfeede'), .85); s.world.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#c4a8ff'), 1)
    cols = [srgb(c) for c in ('#fff4df', '#ffc6d9', '#ffdf8f', '#9be8d8')]; me = wedge(); m = mat('step', (1, 1, 1), .4); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(i.outputs['Color'], b.inputs['Base Color']); nt.links.new(i.outputs['Color'], b.inputs['Emission Color']); nt.links.new(i.outputs['Alpha'], b.inputs['Emission Strength']); me.materials.append(m)
    for k in range(-26, 48):
        o = obj('step', me); a = -math.pi/2+k*DA; T = k*BEAT; o.modifiers.new('b', 'BEVEL').width = .04; o.modifiers['b'].segments = 3; c = np.array(cols[k % 4])
        def st(t, a=a, k=k, T=T):
            u = t-T; dip = -.16*math.exp(-6*u)*math.cos(16*u) if u >= 0 else 0; return dict(loc=(0, 0, -k*DZ+dip), rot=(0, 0, a))
        bake(o, st)
        for f in range(-1, N+2):
            u = f/FPS-T; g = math.exp(-3.2*u) if u >= 0 else 0; o.color = (*(c*(1-.75*g)+np.array(srgb('#ff5a36'))*.75*g), .9*g); o.keyframe_insert('color', frame=f)
    obj('core', pill('core', .62, -30, 20, .1, 64), mat('core', srgb('#ff8f6b'), .35))
    bake(ball(), lambda t: dict(loc=pos(t), rot=(0, 0, ang(t))))
    # the light rig rides down with the ball
    rig = link(D.objects.new('rig', None)); bake(rig, lambda t: dict(loc=(0, 0, -t/BEAT*DZ), rot=(0, 0, t/BEAT*DA)))
    for l in (area((-5, -6, 7), (0, -1, 0), 3.5, 560, srgb('#fff3e0')), area((6, -4, 2.5), (0, -1, 0), 3, 330, srgb('#ffb3cf')), area((0, 7, 3), (0, 0, 0), 5, 420, srgb('#8effe2'))): l.parent = rig
    def rel(t, r, da, z): a = ang(t)+da; return (r*math.cos(a), r*math.sin(a), -t/BEAT*DZ+z)
    camera([(t, rel(t, lerp(8.2, 7.6, t/8), .12+.55*math.sin(t*.5), 3.9+.4*math.sin(t*.8)), rel(t, 1.0, 0, .35)) for t in np.linspace(0, 8, 17)], pos, 42, 1.8,
           aim0=(0, -1, .35), aim1=(math.cos(ang(8)), math.sin(ang(8)), .35))

if __name__ == '__main__': run('stairs', build)
