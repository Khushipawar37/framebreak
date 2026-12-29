"""Room 3, Glass. Fluted panes revolve around the ball and pull it to pieces."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

def pos(t): return (0, 0, 1.5+.22*math.sin(t*math.pi/2))

def pane(w=1.75, h=3.7, d=.16, flutes=9, sx=208):
    x = np.linspace(-w/2, w/2, sx); front = [-d/2-.055*abs(math.sin(math.pi*flutes*(a/w+.5))) for a in x]; v = []; f = []
    for a, y in zip(x, front): v += [(a, y, 0), (a, y, h), (a, d/2, 0), (a, d/2, h)]
    for i in range(sx-1):
        p = 4*i; r = p+4; f += [(p, r, r+1, p+1), (p+2, p+3, r+3, r+2), (p+1, r+1, r+3, p+3), (p, p+2, r+2, r)]
    e = 4*(sx-1); f += [(0, 1, 3, 2), (e, e+2, e+3, e+1)]
    m = mesh('pane', v, f, False); return m

def build(s):
    s.cycles.transmission_bounces = 14; s.cycles.max_bounces = 14; s.cycles.samples = max(24, s.cycles.samples)
    world(srgb('#cfe0ff'), .7); cyc(srgb('#2f55ff'), .5, y=10, z=-.45)
    g = mat('glass', (.97, .99, 1), .02, Transmission_Weight=1., IOR=1.46); me = pane(); n = 8
    disc = obj('sun', lathe('sun', [(0, 0), (2.7, 0), (2.7, .1), (0, .1)], 96), mat('sun', srgb('#ffd9ec'), .5), (0, 6.2, 2.2)); disc.rotation_euler = (math.pi/2, 0, 0)
    for i in range(n):
        o = obj('pane', me, g)
        def st(t, i=i):
            a = 2*math.pi*(i/n)+t*math.pi/4; r = 2.05+.35*math.sin(t*math.pi/2-1.2)*ss(.6, 2, t)
            tw = sum(math.pi/2*ss(T, T+.9, t-i*.05) for T in (2., 4., 5.6))
            return dict(loc=(r*math.cos(a), r*math.sin(a), -.42), rot=(0, 0, a+math.pi/2+tw))
        bake(o, st)
    base = obj('plinth', pill('plinth', 3.1, -.5, -.42, .03, 128), mat('plinth', srgb('#1531b8'), .25))
    bake(ball(), lambda t: dict(loc=pos(t), rot=(0, 0, t)))
    area((-5, -3, 7), (0, 0, 1.4), 3, 520); area((6, -1, 4), (0, 0, 1.4), 2, 300, srgb('#ffc2dd')); area((0, 5, 7), (0, 6.2, 2), 3, 260)
    camera([(0, (-2, -8.5, 2.6), (0, 0, 1.5)), (3, (-2.8, -10, 3.4), (0, 0, 1.4)), (6, (2.4, -10, 2.4), (0, 0, 1.45)), (8, (1, -8.4, 2), (0, 0, 1.5))], pos, 46, 2.2, aim0=(.05, -1, .02))

if __name__ == '__main__': run('glass', build)
