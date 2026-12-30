"""Domino. One push, and the whole spiral goes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    sky([(-1, srgb('#d8e4ea')), (1, srgb('#ffffff'))], .5); cyc(srgb('#ece6dc'), .45, y=26, front=-40, w=90)
    # a spiral that unwinds into a long wave
    pts = [np.array((r*math.cos(a), r*math.sin(a))) for a in np.linspace(0, math.tau*4.6, 4000) for r in (1.6+a*.262,)]; seg = [pts[0]]; L = 0; sp = .30; P = []
    acc = 0
    for a, b in zip(pts, pts[1:]):
        d = np.linalg.norm(b-a); acc += d
        if acc >= sp: acc -= sp; P.append((b, math.atan2(*(b-a)[::-1])))
    P = P[::-1]; n = len(P); w, th, h = .48, .085, .92; tilt_end = math.acos(min(1, th/sp*1.0)); lean = math.pi/2-math.asin(min(.99, th/sp)); lean = 1.265
    cols = ['#e4342b', '#f0672c', '#f7a531', '#f5cf3c', '#8dc04a', '#2ea58b', '#2a7fc4', '#4a4fc0', '#8a3fb4', '#d13a86']; me = {}
    for i, hx in enumerate(cols):
        m = mat('dom', srgb(hx), .28, Coat_Weight=.5, Coat_Roughness=.08); import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(th, w, h), verts=b.verts); bmesh.ops.translate(b, vec=(-th/2, 0, h/2), verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:], offset=.016, segments=3, affect='EDGES', profile=.5); q = D.meshes.new('d'); b.to_mesh(q); b.free(); q.materials.append(m); me[i] = q
    T = lambda i: .9+6.0*(i/n)**.80
    for i, (p, a) in enumerate(P):
        a += math.pi; o = obj('d', me[int(i/n*len(cols)*1.999) % len(cols)], None, (p[0]+th/2*math.cos(a), p[1]+th/2*math.sin(a), 0)); o.rotation_mode = 'XYZ'
        def st(t, i=i, a=a):
            u = t-T(i); th_ = 0 if u <= 0 else min(lean, 9.5*u*u+1.1*u) if u < 1 else lean
            if th_ >= lean: v = u-.31; th_ = lean-.035*abs(math.sin(v*22))*math.exp(-v*9) if v > 0 else lean
            return dict(rot=(0, th_, a))
        bake(o, st)
    bl = ball(mat('steel', (.8, .8, .82), .08, Metallic=1.), .30, 64); p0, a0 = P[0]; a0 += math.pi; dr = np.array((math.cos(a0), math.sin(a0)))
    bake(bl, lambda t: dict(loc=(*(p0-dr*(.36+.9*max(0, .92-t)*1.6 if t < .92 else .36+.03*(t-.92))), .30), rot=(0, 0, 0)))
    area((-9, -7, 12), (0, 0, 0), 4, 2600, srgb('#fff0da')); area((12, 4, 8), (0, 0, 0), 4, 1300, srgb('#cfe2ff'))
    # one slow crane move: beside the ball, then straight up while the wave runs round and round below
    p = P[0][0]; p = p/np.linalg.norm(p); near = np.array((p[0]*12.4, p[1]*12.4, 2.6)); far = np.array((.6, -13.6, 17.6)); start = np.array((*(p0-dr*.7), .4)); keys = []
    for t in np.linspace(0, 8, 33):
        k = ss(.9, 7.2, t); look = start*(1-ss(.8, 4.4, t))+np.array((0, -.3, 0))*ss(.8, 4.4, t); up = k**.8
        keys.append((t, (near[0]+(far[0]-near[0])*k, near[1]+(far[1]-near[1])*k, near[2]+(far[2]-near[2])*up), tuple(look)))
    move(keys, 29, 4, lambda t: (*(p0*(1-ss(.8, 4.4, t))), .4))

if __name__ == '__main__': run('domino', build)
