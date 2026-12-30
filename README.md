# Framebreak

**Eight seconds is plenty.** Twenty-eight very short animated films about things you already know: a donut being glazed, a watch from the inside, a door in the desert, dominoes, jellyfish, rain on a window. Eight of them are a scroll tour on the home page; the rest are a deck of cards in the gallery. There is also a longer one, *One ball, eight rooms* (1:04).

Watch: https://khushipawar37.github.io/framebreak/ and https://khushipawar37.github.io/framebreak/gallery.html

There is no stock footage, no sampled audio and no downloaded 3D model. Every scene is modelled and animated in Python and path-traced, and every soundtrack is synthesised.

## How it is made

| File | What it does |
|---|---|
| `studio/stage.py`, `studio/kit.py` | Scene, camera, lights, materials and shapes on Blender's Cycles renderer |
| `studio/clips/*.py` | One file per stand-alone film: 8 seconds, 240 frames |
| `studio/rooms/*.py` | The eight rooms of the ball film |
| `studio/foley.py` | A soundtrack for each stand-alone film, timed to its picture |
| `studio/score.py` | The ball film's score, at 120 BPM |
| `studio/render.sh` | Renders films at 1920 × 1080 and resumes if interrupted |
| `studio/publish.py` | Writes the web versions to `docs/media` |
| `docs/clips.js` | The list of films: order, words and colours. The first eight are the home page |
| `docs/` | The site: plain HTML, CSS and JavaScript |

```sh
python3.13 -m venv ~/.cache/framebreak/venv
~/.cache/framebreak/venv/bin/pip install bpy numpy scipy pillow opencv-python-headless imageio-ffmpeg
```

Two files go in `~/.cache/framebreak`: `ffmpeg`, and `ArchivoBlack.ttf` (the weight-900 instance of [Archivo](https://github.com/Omnibus-Type/Archivo), used for the letters). Then:

```sh
cd studio
export FB_WORK=~/.cache/framebreak
$FB_WORK/venv/bin/python clips/donut.py still 60,120 50   # quick look at two frames at half size
./render.sh donut watch door
$FB_WORK/venv/bin/python foley.py donut watch door
$FB_WORK/venv/bin/python publish.py donut watch door
```

The ball film needs all eight rooms: render `pins silk glass fuzz slice stairs puff again`, then run `score.py` and `publish.py film`.
