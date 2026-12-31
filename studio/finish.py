"""Finish a long film: plates from Blender (or none), a soft bloom, titles from the browser on top.

python finish.py <film> [bloom]   reads $FB_WORK/frames/<film>/ and $FB_WORK/titles/<film>/, writes clips/<film>.mp4
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np, imageio_ffmpeg
WORK = os.environ.get('FB_WORK', os.path.expanduser('~/.cache/framebreak'))

def finish(plate, title, bloom=.5):
    im = cv2.imread(plate).astype(np.float32)/255 if plate else np.zeros((1080, 1920, 3), np.float32)
    if plate and bloom:
        hot = np.clip(im-.72, 0, 1)*im.max(2, keepdims=True); small = cv2.resize(hot, (480, 270), interpolation=cv2.INTER_AREA)
        b = sum(w*cv2.GaussianBlur(small, (0, 0), s) for s, w in ((2, .9), (7, .8), (22, .6))); im = 1-(1-im)*(1-np.clip(bloom*cv2.resize(b, (1920, 1080), interpolation=cv2.INTER_CUBIC), 0, 1))
    if title:
        t = cv2.imread(title, cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        im = t[..., :3] if t.shape[2] == 3 else im*(1-t[..., 3:])+t[..., :3]*t[..., 3:]
    return (np.clip(im, 0, 1)*255+.5).astype(np.uint8)

if __name__ == '__main__':
    f = sys.argv[1]; bloom = float(sys.argv[2]) if len(sys.argv) > 2 else .5
    a, b = (sorted(glob.glob(f'{WORK}/{d}/{f}/*.png')) for d in ('frames', 'titles')); n = max(len(a), len(b)); a = a or [None]*n; b = b or [None]*n; assert len(a) == len(b) == n, (len(a), len(b))
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv444p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', f'{WORK}/clips/{f}.mp4'], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as ex:
        for i in range(0, n, 24):
            for im in ex.map(lambda q: finish(*q, bloom), zip(a[i:i+24], b[i:i+24])): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print(f, n, 'frames')
