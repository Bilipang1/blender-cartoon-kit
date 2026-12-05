"""THE FINAL PICTURE (SKILL.md step 6): the whole film in its built world, every frame with the look, joined like the
blocked film with the voice and the captions.

    python final.py <film> [--shots 2,5] [--scale 100] [--samples 64]
        runs every shot file (or the ones named) as it is, with the world on and every frame asked for, one Blender for
        a shot: the place is built once and the frames are rendered in a row -> films/<film>/out/final/sNN/sNN_fFFF.png
        and out/final/sNN.mp4. Frames already on disk are kept: run it again after a stop and it goes on.
        When every shot of the plan has its clip: join.py --final -> out/FINAL.mp4.
ASK FIRST: a frame is about 33 s at 40 % size on this PC and several times that at full size, so a 20 s film is many
hours. Only after the user has passed the check frames (look.py). No sound work here: sound and the mix are the user's.
Not built: blur on a whip or a flight, wipes made of dust or smoke.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS = os.path.abspath(os.path.join(HERE, "..", "..", "films"))
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
sys.path.append(os.path.join(HERE, "..", "film"))
import plan


def main(film, shots=None, scale="100", samples="64"):
    d = os.path.join(FILMS, film); rows = plan.rows(film)
    for r in rows:
        if shots and r["n"] not in shots: continue
        env = dict(os.environ, BLENDER_SHORT_WORLD="1", WORLD_FRAMES="all", WORLD_SCALE=scale, WORLD_SAMPLES=samples)
        p = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", os.path.join(d, "shots", f"s{r['n']:02d}.py")], env=env, capture_output=True, text=True)
        txt = p.stdout + p.stderr; done = [l for l in txt.splitlines() if l.startswith("FINAL_SHOT")]
        print(done[0] if done else f"s{r['n']:02d}: NOT DONE\n" + txt[-1500:])
    if all(os.path.exists(os.path.join(d, "out", "final", f"s{r['n']:02d}.mp4")) for r in rows):
        subprocess.run([sys.executable, os.path.join(HERE, "..", "film", "join.py"), film, "--final"], check=True)
    else: print("not joined: some shots have no final clip yet")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    opt = lambda k, dflt: a[a.index(k) + 1] if k in a else dflt
    main(a[0], [int(x) for x in opt("--shots", "").split(",") if x] or None, opt("--scale", "100"), opt("--samples", "64"))
