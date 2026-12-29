"""Boat. A folded page crosses an ocean at sunset."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

G = {}
def track(t): return (-.6+.42*t, 6+.30*t)
def update(t):
    dg = bpy.context.evaluated_depsgraph_get(); e = G['sea'].evaluated_get(dg); x, y = track(t); z = []
    for a, b in ((0, 0), (.5, 0), (-.5, 0), (0, .5), (0, -.5)):
        ok, p, *_ = e.ray_cast(Vector((x+a, y+b, 30)), Vector((0, 0, -1))); z.append(p.z if ok else 0)
    o = G['boat']; o.location = (x, y, sum(z)/5+.02); o.rotation_euler = (math.atan(z[3]-z[4])*.8, -math.atan(z[1]-z[2])*.8, .5+.12*math.sin(t*.8))

def build(s):
    s.render.use_motion_blur = False; s.cycles.samples = max(28, s.cycles.samples)
    sky([(-1, srgb('#3a1c2c')), (-.01, srgb('#ff9a52')), (.03, srgb('#ffb469')), (.10, srgb('#f0787a')), (.28, srgb('#7a5a9c')), (1, srgb('#1c2a5e'))], .9)
    me = mesh('sea', [(0, 0, 0)], []); o = G['sea'] = obj('sea', me, None); m = o.modifiers.new('ocean', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 5; m.resolution = m.viewport_resolution = 14; m.spatial_size = 42; m.size = 1; m.wave_scale = 1.25; m.choppiness = 1.15; m.wind_velocity = 11; m.wave_scale_min = .01; m.random_seed = 4; m.wave_alignment = .35; m.use_normals = False; m.use_foam = True; m.foam_layer_name = 'foam'; m.foam_coverage = -.08
    for f in (-1, N+1): m.time = f/FPS*.85; m.keyframe_insert('time', frame=f)
    o.location = (0, 0, 0)
    w = mat('water', (.004, .022, .030), .06, IOR=1.33, Specular_IOR_Level=.8); a = node(w, 'Attribute', attribute_name='foam'); fo = ramp(w, a.outputs['Fac'], [(.08, (0, 0, 0)), (.5, (1, 1, 1))]); mx = node(w, 'MixRGB'); mx.inputs[1].default_value = (.004, .024, .034, 1); mx.inputs[2].default_value = (.75, .72, .72, 1); wire(w, fo, mx.inputs[0]); wire(w, mx.outputs[0], bsdf(w).inputs['Base Color']); wire(w, ramp(w, a.outputs['Fac'], [(.05, (.06,)*3), (.5, (.7,)*3)]), bsdf(w).inputs['Roughness']); bump(w, noise_tex(w, 5, 6, .6), .22, .03); o.data.materials.append(w)
    p = mat('paper', srgb('#fff6ea'), .75, Transmission_Weight=.0, Subsurface_Weight=.3, Subsurface_Scale=.08); L, H, W_ = .72, .30, .24
    v = [(-L, 0, H), (L, 0, H), (-.36, W_, .06), (.36, W_, .06), (-.36, -W_, .06), (.36, -W_, .06), (-.40, 0, -.10), (.40, 0, -.10), (0, 0, .66), (-.40, .015, .06), (.40, .015, .06), (0, W_+.05, .20), (0, -W_-.05, .20)]
    f = [(0, 6, 2), (2, 6, 7, 3), (3, 7, 1), (0, 4, 6), (4, 5, 7, 6), (5, 1, 7), (0, 2, 11), (2, 3, 11), (3, 1, 11), (0, 12, 4), (4, 12, 5), (5, 12, 1), (9, 10, 8)]
    b = G['boat'] = obj('boat', mesh('boat', v, f, False), p); so = b.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012
    sun((-.30, -1, -.115), 3.2, srgb('#ffb070'), .02); d = Vector((.30, 1, .085)).normalized()*400; dsc = obj('sun', lathe('sun', [(0, 0), (8.5, 0)], 64), glow('sun', srgb('#ffd9a0'), 26), tuple(d)); dsc.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); area((-5, 0, 4), (0, 6, 0), 4, 420, srgb('#ffd0b8'))
    move([(0, (-3.4, -.2, 1.5), (-.4, 6.6, .55)), (4, (-1.6, 1.4, 1.25), (1.0, 7.4, .55)), (8, (.8, 3.0, 1.7), (2.9, 9, .7))], 42, 2.2, lambda t: (*track(t), .3))

if __name__ == '__main__': run('boat', build, update)
