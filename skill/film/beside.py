"""EACH SHOT BESIDE THE REFERENCE ROW IT NAMES (the plan's last cell: the row it follows, or the row it borrows a part
from). A shot that is wholly the film's own has no row and is skipped.

    python beside.py <film> [shot numbers]          all shots of the plan, or only those named

For each shot it writes, in films/<film>/out/beside/:
    sNN_vs_<Video>_rNN.mp4    both playing, the reference on the left, ours on the right; the shorter one holds its last frame
    sNN_vs_<Video>_rNN.jpg    six frames of each at the same shares of its length (start, 20 %, ... end), the reference on top
and prints how much the picture moves in each sixth of both clips (the typical shift of the picture from one frame to
the next, in pixels at 270 x 480: the same measure as camera/motion_profile.py). Where ours looks wrong beside the row,
the row wins.
"""
import os, shutil, subprocess, sys, tempfile
import cv2, numpy as np
import plan

FONT = "C:/Windows/Fonts/arialbd.ttf"
W, H = 540, 960


def _frames(path, a, b):
    cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES, a); out = []
    for _ in range(a, b + 1):
        ok, im = cap.read()
        if not ok: break
        out.append(im)
    return out


def _moves(F):
    """the picture's typical shift from each frame to the next, pixels at 270 x 480"""
    g = [cv2.cvtColor(cv2.resize(f, (270, 480)), cv2.COLOR_BGR2GRAY) for f in F]
    return [float(np.median(np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(g[i], g[i + 1], None, 0.5, 4, 25, 3, 7, 1.5, 0), -1, 0)))) for i in range(len(g) - 1)]


def _row(F, first, tag):
    tiles = []
    for k in range(6):
        i = round(k * (len(F) - 1) / 5); t = cv2.resize(F[i], (270, 480)); s = f"{tag} f{first + i}"
        cv2.rectangle(t, (0, 0), (270, 30), (0, 0, 0), -1); cv2.putText(t, s, (6, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(t)
    return np.hstack(tiles)


def one(film, r):
    if not r["ref"]: print(f"s{r['n']:02d}: the film's own shot, no reference row to put beside it"); return
    ref = plan.ref_row(r["ref"]); ours = os.path.join(plan.FILMS, film, "out", f"s{r['n']:02d}.mp4")
    if not ref["video"]: raise SystemExit(f"the reference video for {ref['name']} is not in {plan.REFS}")
    if not os.path.exists(ours): raise SystemExit(f"s{r['n']:02d} is not rendered yet: {ours}")
    out = os.path.join(plan.FILMS, film, "out", "beside"); os.makedirs(out, exist_ok=True)
    name = os.path.join(out, f"s{r['n']:02d}_vs_{ref['name'].replace(' ', '_')}")
    A, B = _frames(ref["video"], ref["a"], ref["b"]), _frames(ours, 0, 10 ** 6)
    cv2.imwrite(name + ".jpg", np.vstack([_row(A, ref["a"], "REF " + ref["name"]), _row(B, r["a"], f"OURS s{r['n']:02d}")]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    n = max(len(A), len(B)); work = tempfile.mkdtemp(); shutil.copy(FONT, os.path.join(work, "f.ttf"))
    side = lambda i, k, first, tag: (f"[{i}:v]trim=start_frame={k[0]}:end_frame={k[1] + 1},setpts=PTS-STARTPTS,fps={plan.FPS},scale={W}:{H},tpad=stop_mode=clone:stop={n - (k[1] - k[0] + 1)},"
                                     f"drawtext=fontfile=f.ttf:text='{tag} %{{eif\\:min(n,{k[1] - k[0]})+{first}\\:d}}':x=16:y=16:fontsize=34:fontcolor=white:borderw=4:bordercolor=black[v{i}]")
    graph = side(0, (ref["a"], ref["b"]), ref["a"], "REF " + ref["name"] + " f") + ";" + side(1, (0, len(B) - 1), r["a"], f"OURS s{r['n']:02d} f") + ";[v0][v1]hstack"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ref["video"], "-i", ours, "-filter_complex", graph, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", name + ".mp4"], check=True, cwd=work)
    shutil.rmtree(work)
    ma, mb = _moves(A), _moves(B); six = lambda m: [float(np.median(m[round(k * len(m) / 6):max(round(k * len(m) / 6) + 1, round((k + 1) * len(m) / 6))])) for k in range(6)]
    print(f"s{r['n']:02d} ({len(B)} frames) beside {ref['name']} ({len(A)} frames, measured: {ref['cam']})")
    print("  picture shift a frame, by sixths   ref : " + "  ".join(f"{x:5.1f}" for x in six(ma)) + f"   top {max(ma):.1f}")
    print("                                    ours: " + "  ".join(f"{x:5.1f}" for x in six(mb)) + f"   top {max(mb):.1f}")
    print("  ->", name + ".mp4 / .jpg")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    want = [int(x) for x in sys.argv[2:]]
    for r in plan.rows(sys.argv[1]):
        if not want or r["n"] in want: one(sys.argv[1], r)
