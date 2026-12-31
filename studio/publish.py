"""Write everything the site needs into docs/media.

python publish.py [clip ...]   web versions of the clips (all by default)
python publish.py film         the 64-second film, one room after another
"""
import json, os, subprocess, sys
from score import FF, ORDER, WORK
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs'); OUT = f'{DOCS}/media'; os.makedirs(f'{OUT}/small', exist_ok=True); os.makedirs(f'{OUT}/tour', exist_ok=True)
js = open(f'{DOCS}/clips.js').read(); CLIPS = {c['id']: c for c in json.loads(js[js.index('['):js.rindex(']')+1])}
ff = lambda *a: subprocess.run([FF, '-v', 'error', '-y', *a], check=True)
# five frames in and out of one flat colour, so a clip can follow any other, or itself
edge = lambda c, sec=8: f"fade=t=in:s=0:n=5:color=0x{c[1:]},fade=t=out:s={sec*30-5}:n=5:color=0x{c[1:]}"
RED = '#e3221a'
FINISH = 'format=yuv444p,noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
TAG = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart']
X264 = ['-c:v', 'libx264', '-preset', 'slow']
only = sys.argv[1:] or [*CLIPS, 'film']
for r in (r for r in only if r != 'film'):
    src = f'{WORK}/clips/{r}.mp4'; sec = CLIPS[r].get('sec', 8); e = edge(RED if r in ORDER else CLIPS[r]['bg'], sec)
    snd = ['-ss', str(ORDER.index(r)*8), '-t', '8', '-i', f'{WORK}/score.wav'] if r in ORDER else ['-i', f'{WORK}/audio/{r}.wav']
    ff('-i', src, *snd, '-map', '0:v', '-map', '1:a', '-vf', f'{e},{FINISH}', '-af', f'afade=t=in:d=0.03,afade=t=out:st={sec-.15 if sec == 8 else sec-.6}:d={.15 if sec == 8 else .6}', *X264, '-crf', '23', '-maxrate', '9M', '-bufsize', '18M', '-c:a', 'aac', '-b:a', '192k', '-t', str(sec), *TAG, f'{OUT}/{r}.mp4')
    ff('-i', src, '-vf', f'{e},scale=640:-2:flags=lanczos,{FINISH}', '-an', *X264, '-crf', '27', *TAG, f'{OUT}/small/{r}.mp4')
    if r in [*CLIPS][:8]: ff('-i', src, '-vf', f'{e},scale=1280:-2:flags=lanczos,{FINISH}', '-an', *X264, '-crf', '26', '-maxrate', '2500k', '-bufsize', '5M', *TAG, f'{OUT}/tour/{r}.mp4')   # light enough to start at once while scrolling
    for w, d in ((1600, OUT), (800, f'{OUT}/small')): ff('-ss', str(CLIPS[r]['thumb']/30), '-i', src, '-frames:v', '1', '-vf', f'scale={w}:-2:flags=lanczos', '-q:v', '3', '-update', '1', f'{d}/{r}.jpg')
if 'film' in only:
    ins = [x for r in ORDER for x in ('-i', f'{WORK}/clips/{r}.mp4')]; n = len(ORDER)
    g = ';'.join(f'[{i}:v]{edge(RED)}[v{i}]' for i in range(n))+';'+''.join(f'[v{i}]' for i in range(n))+f'concat=n={n},{FINISH}[v]'
    ff(*ins, '-i', f'{WORK}/score.wav', '-filter_complex', g, '-map', '[v]', '-map', f'{n}:a', '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '224k', *TAG, f'{OUT}/framebreak.mp4')
