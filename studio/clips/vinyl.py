"""Vinyl. The needle comes down and side A begins."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def build(s):
    sky([(-1, (.01, .006, .01)), (0, (.05, .02, .03)), (1, (.02, .02, .04))], .6)
    W = wood('walnut', srgb('#241008'), srgb('#7a4322'), .9, .3, (.6, 7, 7)); steel = mat('steel', (.72, .72, .74), .2, Metallic=1.); black = mat('black', (.012, .012, .014), .35, Coat_Weight=.4)
    obj('table', mesh('t', [(-40, -40, -.9), (40, -40, -.9), (40, 40, -.9), (-40, 40, -.9)], [(0, 1, 2, 3)]), mat('table', srgb('#2b1016'), .4))
    box('plinth', (8.4, 6.6, .7), W, (.9, 0, -.45), .08); obj('platter', pill('platter', 3.12, -.1, .06, .03, 128), steel)
    v = mat('vinyl', (.008, .008, .009), .26, Specular_IOR_Level=.75, Anisotropic=.93); tg = node(v, 'Tangent', direction_type='RADIAL', axis='Z'); wire(v, tg.outputs[0], bsdf(v).inputs['Tangent'])
    c = node(v, 'TexCoord'); L = node(v, 'VectorMath', operation='LENGTH'); wire(v, c.outputs['Object'], L.inputs[0]); nz = node(v, 'TexNoise', noise_dimensions='1D', Scale=1.0, Detail=0.); mul = node(v, 'Math', operation='MULTIPLY'); mul.inputs[1].default_value = 34; wire(v, L.outputs['Value'], mul.inputs[0]); wire(v, mul.outputs[0], nz.inputs['W'])
    wire(v, ramp(v, nz.outputs[0], [(.35, (.18,)*3), (.65, (.40,)*3)]), bsdf(v).inputs['Roughness'])
    rec = obj('record', lathe('record', [(0, .07), (2.95, .07), (3.0, .085), (3.0, .11), (2.95, .125), (2.86, .115), (1.12, .115), (1.08, .12), (0, .12)], 192), v)
    lab = obj('label', lathe('label', [(1.05, .1215), (1.04, .128), (0, .128)], 96), mat('label', srgb('#e8472b'), .5)); lab.parent = rec
    cr = mat('cream', srgb('#ffeccf'), .5)
    for z, sz, y in (('NIGHT DRIVE', .19, .52), ('SIDE A   33', .12, -.5), ('FRAMEBREAK', .085, -.72)): o = text(z, sz, cr, (0, y, .1285), extrude=.0004); o.parent = rec
    ring = obj('ring', lathe('ring', [(.98, .1282), (.98, .1290), (.955, .1290), (.955, .1282)], 96), cr); ring.parent = rec
    obj('spindle', pill('sp', .045, .1, .3, .03, 24), steel); bake(rec, lambda t: dict(rot=(.002*math.sin(t*3.49), 0, -t*math.tau*33.333/60)))
    arm = link(D.objects.new('arm', None)); arm.location = (4.15, 2.1, .52)
    obj('base', pill('base', .52, -.1, .22, .05, 64), steel, (4.15, 2.1, 0)); obj('post', pill('post', .17, .1, .62, .04, 48), black, (4.15, 2.1, 0))
    def tube(pts, r, m):
        c = D.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
        for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
        c.materials.append(m); o = link(D.objects.new('tube', c)); o.parent = arm; return o
    tube([(0, 1.0, 0), (0, 0, 0), (0, -2.3, 0), (-.32, -3.35, -.10)], .055, steel); w = obj('weight', pill('w', .23, -.28, .28, .04, 48), steel, (0, .85, 0)); w.rotation_euler = (math.pi/2, 0, 0); w.parent = arm
    h = box('shell', (.26, .62, .10), black, (-.40, -3.60, -.13), .03); h.rotation_euler = (0, 0, -.29); h.parent = arm; ct = box('cart', (.18, .34, .16), mat('cart', srgb('#e8472b'), .3, Coat_Weight=.5), (-.42, -3.68, -.24), .02); ct.rotation_euler = (0, 0, -.29); ct.parent = arm
    n = obj('needle', lathe('needle', [(0, -.085), (.006, -.07), (.016, 0), (0, 0)], 12), steel, (-.46, -3.80, -.31)); n.parent = arm
    a0, a1 = -.02, -.352
    bake(arm, lambda t: dict(rot=(-.075*(1-ss(2.0, 2.9, t))+.0016*math.sin(t*3.49)*ss(2.9, 3.1, t), 0, lerp(a0, a1, ss(.3, 1.9, t))-.012*max(0, t-2.9))))
    area((-5, 6, 4.5), (0, 0, 0), 1.4, 760, srgb('#ffc890')); area((6, 5, 3.5), (1, 0, 0), .8, 130, srgb('#ff5a8a')); area((-6, -4, 3), (0, 0, 0), 1.2, 160, srgb('#7aa0ff')); area((-1, -7, 5), (1.5, -1, 0), 2.5, 520, srgb('#ffd9b0')); area((1, 3, 8), (1, 0, 0), 3, 420, srgb('#ffe9d0'))
    move([(0, (-1.8, -6.6, 4.6), (.8, 0, 0)), (2.4, (.6, -4.8, 1.9), (2.0, -1.1, .15)), (4.4, (.9, -3.9, 1.0), (2.25, -1.3, .2)), (8, (-2.8, -4.6, 1.7), (.7, -.4, 0))], 50, 1.8, lambda t: (2.38, -1.35, .15) if t < 5 else tuple(np.array((2.38, -1.35, .15))*(1-ss(5, 7, t))+np.array((.2, -.9, .1))*ss(5, 7, t)))

if __name__ == '__main__': run('vinyl', build)
