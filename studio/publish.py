"""Join the rooms into the film and write everything the site needs into docs/media."""
import os, subprocess, sys
from score import FF, ORDER, WORK
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'media'); os.makedirs(OUT, exist_ok=True)
THUMB = dict(pins=70, silk=60, glass=95, fuzz=110, slice=105, stairs=100, puff=170, again=130)
RED = '0xE3221A'
ff = lambda *a: subprocess.run([FF, '-v', 'error', '-y', *a], check=True)
# five frames in and out of flat ball red: every room can follow any other, or itself
EDGE = f'fade=t=in:s=0:n=5:color={RED},fade=t=out:s=235:n=5:color={RED}'
FINISH = 'format=yuv444p,noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
TAG = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart']
only = sys.argv[1:] or ORDER
for r in (r for r in only if r != 'film'):
    src = f'{WORK}/clips/{r}.mp4'
    ff('-i', src, '-vf', f'{EDGE},scale=1280:-2:flags=lanczos,{FINISH}', '-an', '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', *TAG, f'{OUT}/{r}.mp4')
    ff('-ss', str(THUMB[r]/30), '-i', src, '-frames:v', '1', '-vf', 'scale=1600:-2:flags=lanczos', '-q:v', '3', '-update', '1', f'{OUT}/{r}.jpg')
if only == ORDER or only == ['film']:
    ins = [x for r in ORDER for x in ('-i', f'{WORK}/clips/{r}.mp4')]; n = len(ORDER)
    g = ';'.join(f'[{i}:v]{EDGE}[v{i}]' for i in range(n))+';'+''.join(f'[v{i}]' for i in range(n))+f'concat=n={n},{FINISH}[v]'
    ff(*ins, '-i', f'{WORK}/score.wav', '-filter_complex', g, '-map', '[v]', '-map', f'{n}:a', '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '224k', *TAG, f'{OUT}/framebreak.mp4')
