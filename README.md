# Framebreak

Six short films cut from real NASA footage, shown in a gallery you can scrub by colour.

**Watch:** https://khushipawar37.github.io/framebreak/

| Film | What it is |
| --- | --- |
| Liftoff | Artemis II, from sunset on the pad to booster separation |
| Star | Five years of the Sun from the Solar Dynamics Observatory |
| Heat | Rocket engines in black and white |
| Freefall | Orion's return from the Moon, through its own window |
| Needle | The first flights of the X-59 supersonic jet |
| Overview | Earth from the International Space Station |

## How the films are made

The shots are real. The edit, grade, titles and music are code, written with Claude Code.

- `studio/films/*.py`: one cut list per film. Source, in point, length in frames, speed ramp, camera move, grade, and the score written against the cut times.
- `studio/engine.py`: motion-compensated speed ramps, film-style grade (halation, highlight roll-off, vignette, grain), titles, final assembly.
- `studio/score.py`: synthesised instruments and sound design, mixed with location recordings from the same NASA videos.
- `studio/publish.py`: web files, preview loops, posters and the colour bars.
- `docs/`: the site. Plain HTML, CSS and JavaScript with no build step.

To re-render you need Python with `numpy scipy opencv-python-headless pillow`, plus a work folder (`FB_WORK`) holding `ffmpeg`, `Archivo.ttf`, the source clips in `mezz/` and audio in `aud/`. Clips are named `<source>_<start second>.mp4`; `studio/sources.json` lists each source's NASA image library ID.

## Run the site locally

```sh
python3 -m http.server -d docs 8000
```

## Credits

Footage and location sound courtesy of NASA, used under the [NASA media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/). NASA does not endorse this project. The typeface is [Archivo](https://github.com/Omnibus-Type/Archivo), under the SIL Open Font License.
