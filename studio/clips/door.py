"""Door. Someone left one standing in the desert, and it opens."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *

def dune(X, Y):
    a = X*.9+Y*.35+3.2*fbm(X, Y, 16, 3, .5, 2); p = (a/13) % 1; ridge = np.where(p < .72, (p/.72)**1.5, ((1-p)/.28)**1.1); h = 3.4*ridge*(.35+.9*fbm(X, Y, 30, 3, .5, 5))+1.6*fbm(X, Y, 45, 3, .5, 8)
    k = 1/(1+np.exp(-(np.hypot((X-0)*.9, Y-9)-5.0)*1.1)); return h*k+.9*(1-k)-1.0
def build(s):
    sky([(-1, srgb('#c98a5a')), (0, srgb('#ffd9a8')), (.08, srgb('#f7b98c')), (.3, srgb('#8fb0cf')), (1, srgb('#2f5f9e'))], .75)
    sand = mat('sand', srgb('#d9924f'), .8, Sheen_Weight=.2); c = node(sand, 'TexCoord'); mp = node(sand, 'Mapping'); mp.inputs['Rotation'].default_value = (0, 0, .5); wv = node(sand, 'TexWave', Scale=2.6, Distortion=5., Detail=3., Detail_Scale=.7); wire(sand, c.outputs['Object'], mp.inputs[0]); wire(sand, mp.outputs[0], wv.inputs['Vector'])
    for f in (-1, N+1): wv.inputs['Phase Offset'].default_value = f/FPS*.35; wv.inputs['Phase Offset'].keyframe_insert('default_value', frame=f)
    b1 = bump(sand, wv.outputs[0], .38, .05); gr = noise_tex(sand, 90, 3, .7); b2 = node(sand, 'Bump', Strength=.35, Distance=.01); wire(sand, gr, b2.inputs['Height']); wire(sand, b1.outputs[0], b2.inputs['Normal']); wire(sand, b2.outputs[0], bsdf(sand).inputs['Normal']); wire(sand, ramp(sand, noise_tex(sand, .5, 6), [(.35, srgb('#c57b3c')), (.65, srgb('#e6a862'))]), bsdf(sand).inputs['Base Color']); haze(sand, srgb('#ffd0a0'), 25, 260, .8, .92)
    grid('near', -26, 26, -8, 44, 560, 560, dune, sand); grid('far', -190, 190, 43.5, 330, 420, 320, lambda X, Y: dune(X, Y)+(6*fbm(X, Y, 70, 4, .5, 4)-2)*np.clip((Y-44)/60, 0, 1), sand)
    paint = mat('paint', srgb('#0f5f63'), .38, Coat_Weight=.4); h = noise_tex(paint, 1.6, 9, .65, (9, 9, .7)); bump(paint, h, .25, .01); wire(paint, ramp(paint, h, [(.3, srgb('#0a4549')), (.6, srgb('#17787a'))]), bsdf(paint).inputs['Base Color']); brass = mat('brass', srgb('#e0a848'), .2, Metallic=1.); frame = mat('frame', srgb('#f4e8d4'), .5); bump(frame, noise_tex(frame, 2, 8, .6, (8, 8, .8)), .2, .01)
    z0 = -.12; y = 9
    for sz, lo in (((.24, .34, 4.3), (-1.17, y, z0+2.05)), ((.24, .34, 4.3), (1.17, y, z0+2.05)), ((2.9, .42, .28), (0, y, z0+4.3))): box('frame', sz, frame, lo, .03)
    hinge = link(D.objects.new('hinge', None)); hinge.location = (-1.04, y-.02, z0)
    d = box('door', (2.06, .10, 4.12), paint, (1.04, 0, 2.08), .012); d.parent = hinge
    for zz, hh in ((.85, 1.1), (2.95, 1.8)):
        for xx in (.55, 1.53): 
            for sd in (-1, 1): q = box('panel', (.74, .05, hh), paint, (xx, sd*.052, zz), .028); q.parent = hinge
    for sd in (-1, 1): k = obj('knob', lathe('knob', smooth_prof([(0, 0), (.05, 0), (.035, .06), (.05, .09), (.085, .14), (.075, .20), (0, .22)]), 40), brass, (1.90, sd*.05, 1.92)); k.rotation_euler = (math.pi/2 if sd < 0 else -math.pi/2, 0, 0); k.parent = hinge
    bake(hinge, lambda t: dict(rot=(0, 0, -(1.72*ss(1.7, 5.2, t)+.04*math.sin(t*2)*ss(5, 6, t)))))
    # another sky lives inside the frame
    n = mat('night', (0, 0, 0), 1); nt = n.node_tree; nt.nodes.remove(bsdf(n)); em = node(n, 'Emission'); wire(n, em.outputs[0], nt.nodes['Material Output'].inputs['Surface']); c = node(n, 'TexCoord'); vo = node(n, 'TexVoronoi', Scale=9.); wire(n, c.outputs['Object'], vo.inputs['Vector']); st = ramp(n, vo.outputs['Distance'], [(0, (9, 9, 10)), (.07, (0, 0, 0))]); ne = noise_tex(n, .8, 9, .62, (1, 1, 1), 1.2); nb = ramp(n, ne, [(.30, srgb('#04081f')), (.48, srgb('#1d2f8f')), (.60, srgb('#a33fb0')), (.74, srgb('#ffd0e8'))]); ad = node(n, 'MixRGB', blend_type='ADD'); ad.inputs[0].default_value = 1; wire(n, st, ad.inputs[1]); wire(n, nb, ad.inputs[2]); wire(n, ad.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.5
    obj('portal', mesh('p', [(-1.06, y+.10, z0-.3), (1.06, y+.10, z0-.3), (1.06, y+.10, z0+4.2), (-1.06, y+.10, z0+4.2)], [(0, 1, 2, 3)]), n)
    lp_ = node(n, 'LightPath'); st_ = node(n, 'MapRange'); st_.inputs['To Min'].default_value = 7; st_.inputs['To Max'].default_value = 1.5; wire(n, lp_.outputs['Is Camera Ray'], st_.inputs['Value']); wire(n, st_.outputs[0], em.inputs[1])   # it lights the sand more than it dazzles the lens
    sun((-.75, .42, -.33), 4.2, srgb('#ffcf94'), .012)
    move([(0, (4.6, -4.6, 1.5), (.2, 9, 1.9)), (4, (1.7, -2.2, 1.35), (0, 9, 2.0)), (8, (.15, 3.0, 1.75), (0, 9, 2.15))], 32, 5, lambda t: (0, 9, 2))

if __name__ == '__main__': run('door', build)
