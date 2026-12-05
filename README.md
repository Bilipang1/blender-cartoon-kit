# blender-cartoon-kit

![Blender 5.3](https://img.shields.io/badge/Blender-5.3-orange?logo=blender&logoColor=white)
![Python](https://img.shields.io/badge/Python-bpy-blue?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

Python tools for making short cartoon films in **Blender 5.3**: flat, ink-lined cartoon characters standing in a
painted 3D world. Everything is built from code: people, props, terrain, light, camera moves and the film itself, so
a whole short can be planned, blocked and rendered from scripts (by hand or by an AI coding agent).

![Characters and props from the kit](docs/hero.jpg)

## Install as a Blender add-on

1. Download `cartoon_kit-0.2.0.zip` from the [Releases](https://github.com/Bilipang1/blender-cartoon-kit/releases) page.
2. In Blender 5.3: **Edit → Preferences → Get Extensions**, open the **⌄** menu at the top right, choose
   **Install from Disk…** and pick the zip. (Dragging the zip into the Blender window works too.)
3. In the 3D Viewport press **N** and open the **Cartoon Kit** tab.

- **Build Prop** builds the chosen prop (27 of them) in your scene.
- **Build Character Library** draws every character into `library.blend` in a background Blender (about 20 seconds).

Windows only for now: some props paint their lettering with Windows fonts.

## See it

**Characters that act.** Flat cartoon people with ink outlines, built and posed from code: point, wave, laugh, walk.

![Four characters acting](docs/cast_moves.gif)

![The cast sheet](docs/cast.jpg)

**27 props, each built to real size**, painted with the kit's own textures.

![Every prop in the pack](docs/props.jpg)

**Terrain through the seasons.** The same valley in spring, summer, autumn and winter, from one script.

![The same valley in four seasons](docs/seasons.jpg)

## What's inside

| Folder | What it does |
|---|---|
| `skill/characters/` | The cast: flat cartoon people with ink outlines (`cast.py`), a motion library (`motions.py`, `moves.py`), arm and leg IK (`ik.py`, `ik_legs.py`), lip sync from word timings (`voice.py`), hats, hands, faces |
| `skill/camera/` | Named camera moves and shot types (`cam_moves.py`, `cam_shots.py`), a check that each move runs smoothly (`route_check.py`) |
| `skill/stage/` | Puts actors on their marks, facing whoever they talk to |
| `skill/world/` | Painted surfaces with drawn lines (`parts.py`), sign and texture painting, the look pass |
| `skill/assets/objects/` | 27 procedural props (crate, well, cart, fence, lantern, tent, telephone, field gun…), each built to real size |
| `skill/assets/terrain/` | Fields, roads, lanes, trees, rocks, water, ridges, seasons |
| `skill/assets/light/` | Six light presets and 20 painted procedural skies |
| `skill/assets/tex_pack/` | 50 hand-painted-style textures (`png/`) and the painters that make them (`painters.ts`) |
| `skill/film/` | One file per shot, a storyboard plan, joins shots with voice and captions, render checks (black/blur/flash/snap scans) |
| `skill/look/` | Shared colour helpers (`cl_lib.py`) and look checks |

## Needs

- **Blender 5.3** (Windows paths are the defaults; set `BLENDER` to your blender executable elsewhere)
- Optional: **Python with Pillow** on your PATH (`pip install pillow`) for the character picture sheets
  (`CAST.jpg`) and to repaint the stencil labels (`python skill/assets/objects/shell.py`). The add-on and every prop
  work without it.
- Optional: `faster-whisper` and `ffmpeg` for `film/new_film.py` (word timings from a voice-over)
- Some props paint lettering with Windows fonts (Stencil, Arial Bold, Times Bold); on other systems change the `FONT`
  lines at the top of those files.
- Optional sky photo for `world/parts.py`: download *Kloofendal 48d Partly Cloudy (Pure Sky)* 4K EXR from
  [Poly Haven](https://polyhaven.com) (CC0) into `skill/world/hdri/`. Without it a painted sky is used.

## Quick start

Run everything from the repo root, or set `CARTOON_KIT` to the repo folder.

```powershell
cd blender-cartoon-kit
$env:CARTOON_KIT = (Get-Location).Path
blender -b --factory-startup --python-expr "import sys,os; r=os.getcwd(); [sys.path.insert(0, os.path.join(r,'skill',*p.split('/'))) for p in ('assets/objects','assets/tex_pack','world','look')]; import crate; print(len(crate.demo()), 'objects')"
```

That builds a stack of ammo crates. Every prop module has a `demo()` like that. In an open Blender,
`skill/assets/objects/show.py` (with `OBJ = "crate"` set) builds one prop in a small lit test scene.

Build the character library (about 20 seconds):

```powershell
blender -b --factory-startup --python skill/characters/cast.py -- build
```

Start a film from a voice-over (makes `films/<name>/` beside `skill/`):

```powershell
python skill/film/new_film.py myfilm voice.wav script.txt
```

## License

MIT, see [LICENSE](LICENSE).
