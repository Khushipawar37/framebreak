# Framebreak

**See how it works.** Six small films that explain something, 18 to 26 seconds each:

- **Around the world**: seven flights from Delhi and back over the real Earth, along true great-circle routes
- **Hush**: a launch film for a pair of headphones that does not exist, taken apart in the air
- **How a machine reads**: a small neural network recognises a handwritten 3; every line is a real signal inside it
- **You tap Send**: one message, from your thumb to another phone
- **One word at a time**: what a chatbot does before it answers, with GPT-2's real scores
- **Rolling downhill**: how a model learns, worked out by gradient descent on the landscape you see

Then twenty-eight eight-second films made for the joy of it, and a longer one, *One ball, eight rooms* (1:04).

Watch: https://khushipawar37.github.io/framebreak/ and https://khushipawar37.github.io/framebreak/gallery.html

There is no stock footage, no sampled audio and no downloaded 3D model. Scenes are modelled and animated in Python and path-traced, two films are drawn in the browser, and every soundtrack is synthesised.

Borrowed, with thanks: Earth and city lights from NASA's Blue Marble and Black Marble; clouds from [Solar System Scope](https://www.solarsystemscope.com/textures/) (CC BY 4.0); handwritten digits from MNIST; word scores from OpenAI's GPT-2.

## How it is made

| File | What it does |
|---|---|
| `studio/stage.py`, `studio/kit.py` | Scene, camera, lights, materials and shapes on Blender's Cycles renderer |
| `studio/clips/*.py` | One file per stand-alone film: 8 seconds, 240 frames |
| `studio/rooms/*.py` | The eight rooms of the ball film |
| `studio/films/*.py` | The 3D scenes of the long films |
| `studio/films/*.html` | Their titles, or the whole film for *Send* and *One word at a time* |
| `studio/films/learn.py` | Trains the digit network and runs GPT-2, and saves the real numbers |
| `studio/titles.mjs` | Draws those pages in headless Chrome, one picture per frame |
| `studio/finish.py` | Puts picture, glow and titles together |
| `studio/filmsound.py` | Scores and effects for the long films |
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

A long film needs its data, picture, titles and sound, in that order:

```sh
P=$FB_WORK/venv/bin/python
$P films/route.py track && $P films/route.py film
node titles.mjs route all
$P finish.py route && $P filmsound.py route && $P publish.py route
```

`$FB_WORK/earth` holds the maps (`day.jpg`, `night.png`, `cloud.png`) and `$FB_WORK/ml` the digits and GPT-2 files that `learn.py` reads. `send` and `words` are drawn entirely by `titles.mjs`.

The ball film needs all eight rooms: render `pins silk glass fuzz slice stairs puff again`, then run `score.py` and `publish.py film`.
