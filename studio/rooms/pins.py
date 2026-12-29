"""Room 1, Pins. Every bounce sends a wave through a thousand soft pins."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

HITS = [1.5, 2.5, 3.5, 4.5, 5.5, 6.5]            # bounces, on the beat at 120 BPM
SPOT = [(-2.4, -.4), (-.7, .9), (1.1, -.5), (2.5, .8), (.8, .2), (-.9, -.3)]
REST = -.42   # how far the ball presses into the pins

def pos(t):
    pts = [(0., (-3.6, .5))]+list(zip(HITS, SPOT))+[(8.5, (-2, 0))]
    i = max(j for j in range(len(pts)) if pts[j][0] <= max(t, 0)); i = min(i, len(pts)-2)
    (a, p), (b, q) = pts[i], pts[i+1]; u = (t-a)/(b-a); T = b-a
    z = REST+4*(1.15*T*T+.45)*u*(1-u) if i else REST+3.2*(1-((t+.25)/1.75)**2)
    return (lerp(p[0], q[0], u), lerp(p[1], q[1], u), z+R)

def height(x, y, t):
    h = .10*math.sin(x*.9+t*1.3)*math.cos(y*.8-t*.9)
    for T, (a, b) in zip(HITS, SPOT):
        s = t-T
        if s <= 0: continue
        d = math.hypot(x-a, y-b); lag = s-d/5.2
        if lag > 0: h += -.95*math.exp(-d*.42)*math.exp(-lag*2.2)*math.sin(lag*8.2)
        h -= .45*max(0, 1-s/.35)*math.exp(-(d/.9)**2)
    bx, by, bz = pos(t); d = math.hypot(x-bx, y-by); r = R+.05
    return min(h, bz-math.sqrt(r*r-d*d)) if d < r else h   # pins under the ball give way to it

def build(s):
    world(srgb('#ffe7c4'), .32)
    cyc(srgb('#ffcf33'), .7, y=12, z=-1.4)
    m = mat('pin', (1, 1, 1), .5, Sheen_Weight=.4); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeObjectInfo'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); cr = nt.nodes.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = -.62; mr.inputs['From Max'].default_value = .50
    e = cr.color_ramp.elements; e[0].color = (*srgb('#5b1a6e'), 1); e[1].color = (*srgb('#fff3d6'), 1); e[1].position = .92
    for p, c in ((.28, '#d8336b'), (.5, '#ff8a3c'), (.68, '#ffc94d')): x = e.new(p); x.color = (*srgb(c), 1)
    nt.links.new(i.outputs['Location'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    me = pill('pin', .152, -2.6, 0, .1, 24); me.materials.append(m); q = .33
    for r in range(-13, 18):
        for c in range(-17, 18):
            x, y = (c+.5*(r % 2))*q, r*q*.866
            bake(obj('pin', me), lambda t, x=x, y=y: dict(loc=(x, y, height(x, y, t))))
    o = ball()
    def st(t):
        k = sum(math.exp(-((t-h)/.045)**2) for h in HITS); return dict(loc=pos(t), rot=(t*1.3, t*3, 0), scale=1)
    bake(o, st)
    area((-5, -5, 8), (0, 0, 0), 5, 620, srgb('#fff0dc')); area((7, 2, 5), (0, 0, 0), 3, 260, srgb('#ff9ec0')); area((0, 9, 6), (0, 1, 0), 6, 900, srgb('#ffe0a0'))
    camera([(0, (-4, -8, 4), (-2, 0, 1.2)), (1.6, (-3.4, -8.6, 4.6), (-1, 0, .8)), (4.4, (2.6, -8.4, 5.4), (.6, 0, .5)), (7, (3, -8.6, 4), (0, 0, 1)), (8, (1, -8, 3), (-1, 0, 1.4))], pos, 38, .9)

if __name__ == '__main__': run('pins', build)
