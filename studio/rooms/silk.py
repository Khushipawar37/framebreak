"""Room 2, Silk. The ball lands in a sheet of satin and the cloth throws it back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

DIPS = [(1.5, 2.5, 1.7), (3.5, 4.5, 1.9), (5.5, 6.4, 1.5)]   # (touch, leave, depth)

def pos(t):
    for a, b, d in DIPS:
        if a <= t <= b: return (.6*math.sin(t*.9), 0, R-d*math.sin(math.pi*(t-a)/(b-a)))
    a, b, h = (.0, 1.5, 0) if t < 1.5 else (2.5, 3.5, 1.7) if t < 3.5 else (4.5, 5.5, 1.7) if t < 5.5 else (6.4, 8.0, 2.6)
    z = R+3.4*(1-((t+.2)/1.7)**2) if t < 1.5 else R+4*h*((t-a)/(b-a))*(1-(t-a)/(b-a))*(1 if t < 6 else .9)
    return (.6*math.sin(t*.9), 0, z)

def build(s):
    world(srgb('#0b3b34'), .5); cyc(srgb('#063d35'), .55, y=9, z=-3.2)
    n = 110; w = 9.; q = np.linspace(-w/2, w/2, n); v = [(x, y, .05*math.sin(x*2)*math.sin(y*2.3)) for y in q for x in q]
    f = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(n-1) for j in range(n-1)]
    m = mat('satin', srgb('#12a184'), .32, Sheen_Weight=.5, Anisotropic=.6, Specular_IOR_Level=.7, Metallic=.25); o = obj('sheet', mesh('sheet', v, f), m)
    g = o.vertex_groups.new(name='pin'); g.add([i*n+j for i in range(n) for j in range(n) if i in (0, n-1) or j in (0, n-1)], 1, 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); k = c.settings; k.quality = 8; k.mass = .15; k.vertex_group_mass = 'pin'
    k.tension_stiffness = k.compression_stiffness = 9; k.shear_stiffness = 3; k.bending_stiffness = .05; k.tension_damping = 3; k.air_damping = 1.2; k.shrink_min = 0; k.effector_weights.gravity = .12
    c.collision_settings.distance_min = .03; c.collision_settings.collision_quality = 3; c.point_cache.frame_start = 0; c.point_cache.frame_end = N+1
    u = o.modifiers.new('sub', 'SUBSURF'); u.levels = u.render_levels = 1
    b = ball(); bake(b, lambda t: dict(loc=pos(min(8, max(0, t))), rot=(t, t*1.6, 0)))
    b.modifiers.new('col', 'COLLISION'); b.collision.thickness_outer = .03; b.collision.cloth_friction = 12
    area((-6, 1, 7), (0, 0, -.5), 3.5, 900, srgb('#e8fff6')); area((6, 5, 4), (0, 0, 0), 2, 500, srgb('#9dffe0')); area((1, -8, 5), (0, 0, 0), 4, 160, srgb('#ffe2c9'))
    camera([(0, (-2, -7, 3), (0, 0, 1)), (2, (-1.5, -7.8, 4.2), (0, 0, .1)), (5, (2.6, -7.2, 4.6), (0, 0, 0)), (8, (1.4, -7, 3.2), (0, 0, 1.5))], pos, 40, 1.4)
    for fr in range(N+1): s.frame_set(fr)   # simulate once, in order

if __name__ == '__main__': run('silk', build)
