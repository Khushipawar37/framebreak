"""Room 8, Again. The ball bursts, spells out what happens next, and pulls itself back together."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stage import *

from PIL import Image, ImageDraw, ImageFont
C = np.array((0, 0, 1.9)); POP, FORM, BACK, DONE = 1.35, 3.0, 5.3, 6.6
def pos(t): return tuple(C+np.array((0, 0, .15*math.sin(t*math.pi/4))))

def letters(step=.150):
    f = ImageFont.truetype(f'{WORK}/ArchivoBlack.ttf', 400); im = Image.new('L', (1800, 520)); ImageDraw.Draw(im).text((900, 260), 'AGAIN', font=f, fill=255, anchor='mm'); a = np.asarray(im)
    sc = 8.6/(im.getbbox()[2]-im.getbbox()[0]); pts = []; r = 0; y = -1.9
    while y < 1.9:
        x = -4.6+(r % 2)*step/2
        while x < 4.6:
            px, py = int(900+x/sc), int(260-y/sc)
            if 0 <= px < 1800 and 0 <= py < 520 and a[py, px] > 128: pts.append((x, 0, 1.9+y))
            x += step
        y += step*.866; r += 1
    return np.array(pts)

def build(s):
    world(srgb('#6a45c9'), .55); cyc(srgb('#4a22b8'), .75, y=8, z=-.2)
    T = letters(); n = len(T); print('beads', n); g = np.random.default_rng(8); order = g.permutation(n); T = T[order]
    v = g.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); amp = g.uniform(1.4, 3.6, n); size = g.uniform(.060, .083, n); ph = g.uniform(0, 6.28, n); late = g.uniform(0, .5, n)+(T[:, 0]+4.5)/9*.35
    ms = [mat('bead', RED, .25, Coat_Weight=.6), mat('cream', srgb('#ffe9cf'), .3, Coat_Weight=.4), mat('pink', srgb('#ff5c9a'), .3, Coat_Weight=.4), mat('chrome', (.9, .88, .95), .08, Metallic=1.)]
    q = [(math.sin(math.pi*i/14) if 0 < i < 14 else 0, -math.cos(math.pi*i/14)) for i in range(15)]; me = []
    for m in ms: z = lathe('bead', q, 28); z.materials.append(m); me.append(z)
    pick = g.choice(4, n, p=(.60, .18, .14, .08))
    for i in range(n):
        def st(t, i=i):
            c = np.array(pos(t)); a = ss(0, .9, (t-POP)); sw = 1.5*(t-POP); dirv = v[i]; ca, sa = math.cos(sw), math.sin(sw); dv = np.array((dirv[0]*ca-dirv[1]*sa, dirv[0]*sa+dirv[1]*ca, dirv[2]))
            cloud = c+dv*(R*.8+amp[i]*(1-math.exp(-4*max(0, t-POP)))); cloud[2] = max(cloud[2], -.05)
            f = ss(FORM-.9+late[i], FORM+.25+late[i], t); w = T[i]+np.array((0, -.20*math.sin(T[i][0]*1.1-(t-FORM)*5)*ss(3.4, 3.9, t)*(1-ss(5, 5.3, t)), 0)); p = cloud*(1-f)+w*f+np.array((0, -1.2*math.sin(math.pi*f), 0))
            b = ss(BACK+late[i]*.7, DONE-.25+late[i]*.35, t); spin = b*(1-b)*4; p = p*(1-b)+(c+v[i]*R*.7)*b+np.array((math.sin(ph[i])*spin*.7, -spin*.7, math.cos(ph[i])*spin*.7))
            on = 0.001 if t < POP-.03 or t > DONE+.2 else 1; return dict(loc=p, scale=size[i]*on)
        bake(obj('bead', me[pick[i]]), st)
    def bs(t):
        if t < POP-.35: k = 1
        elif t < POP: k = 1-.14*math.sin((t-POP+.35)/.35*math.pi/2)
        elif t < DONE-.05: k = .001
        else: k = max(.001, spring(t-DONE+.05, 2, 6))
        return dict(loc=pos(t), scale=k)
    bake(ball(), bs)
    area((-5, -5, 7), (0, 0, 1.8), 3, 620, srgb('#fff0e0')); area((6, -2, 3), (0, 0, 1.8), 2.5, 420, srgb('#7a6bff')); area((-3, 5, 5), (0, 0, 2), 3, 420, srgb('#ff5f9e'))
    camera([(0, (-1, -9.4, 2.4), (0, 0, 1.9)), (2.4, (-2.2, -11.4, 3), (0, 0, 1.9)), (4.8, (.9, -10.9, 2.3), (0, 0, 1.9)), (8, (0, -8.6, 2.4), (0, 0, 1.9))], pos, 40, 2.4)

if __name__ == '__main__': run('again', build)
