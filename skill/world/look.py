"""LOOK AT THE BUILT WORLD through the shots' own cameras: small check frames, no clip (SKILL.md step 5).

    python look.py <film> 2:30 3:20 6:8,20,34 [--scale 40] [--samples 64]
        shot:frame[,frame...]  (frames of the SHOT, 0 = its first). Each shot file is run as it is with the world
        switched on (BLENDER_SHORT_WORLD=1): films/<film>/world.py builds the real place where the stand-ins stand.
    -> films/<film>/out/world/sNN_fFFF.png, sNN_world.blend (open it to walk round the place), and SHEET.jpg with
       every frame asked for side by side (the picture to look at; nothing is shown before its maker has looked at it).
About 20 s a shot on this PC (the graphics card, 40 % size). The user (2026-11-23): "no need to render the entire video
just the stills will be fine and no need to render those as well i can see the screenshot you use": check frames only.
"""
import os, subprocess, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS = os.path.abspath(os.path.join(HERE, "..", "..", "films"))
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


def main(film, asks, scale="40", samples="64"):
    d = os.path.join(FILMS, film); tiles = []
    for ask in asks:
        n, frames = ask.split(":"); n = int(n)
        env = dict(os.environ, BLENDER_SHORT_WORLD="1", WORLD_FRAMES=frames, WORLD_SCALE=scale, WORLD_SAMPLES=samples)
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(d, "shots", f"s{n:02d}.py")], env=env, capture_output=True, text=True)
        bad = [l for l in (r.stdout + r.stderr).splitlines() if "Traceback" in l or "Error" in l and "HIP" not in l]
        if bad: print(f"s{n:02d}: " + " | ".join(bad[:4])); print((r.stdout + r.stderr)[-1500:])
        for f in frames.split(","):
            p = os.path.join(d, "out", "world", f"s{n:02d}_f{int(f):03d}.png"); im = cv2.imread(p)
            if im is None: print("no picture:", p); continue
            im = cv2.resize(im, (360, 640)); cv2.rectangle(im, (0, 0), (120, 26), (0, 0, 0), -1)
            cv2.putText(im, f"s{n:02d} f{int(f)}", (4, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(im)
    if tiles:
        out = os.path.join(d, "out", "world", "SHEET.jpg"); cv2.imwrite(out, np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90]); print("LOOK", out, len(tiles), "frames")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    opt = lambda k, dflt: a[a.index(k) + 1] if k in a else dflt
    main(a[0], [x for x in a[1:] if ":" in x], opt("--scale", "40"), opt("--samples", "64"))
