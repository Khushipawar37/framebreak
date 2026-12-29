# Framebreak

**One ball, eight rooms.** A 64-second animated film in which a red ball falls through eight rooms, and every room is made of something else: soft pins, satin, fluted glass, fur, slices, stairs, foil balloons and 451 beads.

Watch it: https://khushipawar37.github.io/framebreak/

Each room opens and closes with the lens against the ball, so the rooms cut together without a visible join and the film loops into its own first frame. There is no stock footage, no sampled audio and no downloaded 3D model.

## How it is made

| File | What it does |
|---|---|
| `studio/stage.py` | The ball, the camera dive, lights and materials, on Blender's Cycles renderer |
| `studio/rooms/*.py` | One file per room: 8 seconds, 240 frames |
| `studio/score.py` | The whole soundtrack, synthesised at 120 BPM and cut to picture |
| `studio/render.sh` | Renders rooms at 1920 × 1080 and resumes if interrupted |
| `studio/publish.py` | Joins the film and writes the web versions to `docs/media` |
| `docs/` | The site: plain HTML, CSS and JavaScript |

```sh
python3.13 -m venv ~/.cache/framebreak/venv
~/.cache/framebreak/venv/bin/pip install bpy numpy scipy pillow opencv-python-headless imageio-ffmpeg
```

Two files go in `~/.cache/framebreak`: `ffmpeg`, and `ArchivoBlack.ttf` (the weight-900 instance of [Archivo](https://github.com/Omnibus-Type/Archivo), used for the letters). Then:

```sh
cd studio
export FB_WORK=~/.cache/framebreak
$FB_WORK/venv/bin/python rooms/fuzz.py still 60,120 50   # quick look at two frames at half size
./render.sh pins silk glass fuzz slice stairs puff again
$FB_WORK/venv/bin/python score.py && $FB_WORK/venv/bin/python publish.py
```
