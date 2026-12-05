"""JOIN THE SHOTS INTO ONE CLIP, the way the plan says, with the voice under it and captions.

    python join.py <film>                 -> films/<film>/out/BLOCKED.mp4, and out/joins/join_sNN.jpg for every join;
                                          prints MOTION lines: a still frame inside a move, a move that stops dead
    python join.py <film> --final         the same join on the shots rendered in the built world (world/final.py): out/final/sNN.mp4 -> out/FINAL.mp4
    python join.py <film> --selfcheck     tries a hard cut, a cross-fade and a wipe on plain colour clips and checks the frames

Reads films/<film>/STORYBOARD.md through plan.py and takes the rendered shots films/<film>/out/sNN.mp4 (film.close_shot).
  hard cut       the next shot starts on the frame after the last of the one before
  cross-fade N   the two shots share N frames and one fades into the other over them
  wipe N         the two shots share N frames and the new picture comes in over them, from the right or from the side
                 the row names (wipe 4 from the top). A PLAIN wipe:
                 a stand-in for a wipe made of dust, smoke or steam, which is built with the detailed world
It refuses a plan with a problem and a shot whose clip is not as long as its row says.
Captions: one or two words from words.json, bold white with a thick black outline, 70 % down the frame, each on screen
from its first word until the next caption starts. The voice is laid under the whole clip once, from the film's own
voice.wav (the sound inside the shot clips is not used). Everything is done by ffmpeg.
"""
import json, os, shutil, subprocess, sys, tempfile
import cv2, numpy as np
import plan

FONT = "C:/Windows/Fonts/arialbd.ttf"       # a stand-in: the references' caption face is a heavier rounded one
FPS = plan.FPS
WIPES = dict(right="wipeleft", left="wiperight", top="wipedown", bottom="wipeup")      # where the new picture comes from -> ffmpeg's name (it names where the edge travels to)


def captions(words, t0=0.0, pair=3, gap=0.35):
    """[(start s, end s, text)]: a word of up to `pair` letters goes with the word after it, unless that one is short too
    ("a wooden", "the bathroom", but "box", "in", and "the", "bar"); a caption stays until the
    next one starts, or `gap` seconds after its last word when the voice pauses"""
    out, i = [], 0
    while i < len(words):
        w = [words[i]]; short = lambda x: len("".join(c for c in x["w"] if c.isalnum())) <= pair
        if short(w[0]) and i + 1 < len(words) and not short(words[i + 1]) and not w[0]["w"].rstrip()[-1:] in ".,!?": w.append(words[i + 1])
        i += len(w); out.append([w[0]["s"] - t0, w[-1]["e"] - t0, " ".join(x["w"].strip() for x in w)])
    for k, c in enumerate(out): c[1] = min(out[k + 1][0], c[1] + gap) if k + 1 < len(out) else c[1] + gap
    return [tuple(c) for c in out if c[1] > 0]


def graph(R, size, caps):
    """the ffmpeg filter graph: every shot on the film's clock, joined as its row says, captions on top"""
    W, H = size; t = lambda f: f"{f / FPS:.6f}"; g, acc = [], "v0"
    for i, r in enumerate(R): g.append(f"[{i}:v]fps={FPS},scale={W}:{H},setsar=1,format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[v{i}]")
    for i, r in enumerate(R[1:], 1):
        if r["kind"] == "cut": g.append(f"[{acc}][v{i}]concat=n=2:v=1:a=0,fps={FPS},settb=AVTB[x{i}]")
        else: g.append(f"[{acc}][v{i}]xfade=transition={'fade' if r['kind'] == 'fade' else WIPES[r.get('side', 'right')]}:duration={t(r['fade'])}:offset={t(r['a'] - R[0]['a'] - 0.5)}[x{i}]")      # half a frame early: the first shared frame is already a mix
        acc = f"x{i}"
    size_pt = round(H * 0.048); text = ",".join(f"drawtext=fontfile=f.ttf:textfile=c{k:03d}.txt:fontsize={size_pt}:fontcolor=white:borderw={max(3, round(size_pt * 0.14))}:bordercolor=black:"
                                                f"x=(w-text_w)/2:y=h*0.70-text_h/2:enable='between(t,{a:.3f},{b - 0.001:.3f})'" for k, (a, b, _) in enumerate(caps))
    g.append(f"[{acc}]{text or 'null'}[out]")
    return ";".join(g)


def run(R, clips, out, voice=None, words=None):
    """R = the plan's rows, clips = their mp4s -> one clip at `out`. -> the number of frames it should have"""
    total = R[-1]["b"] - R[0]["a"] + 1; work = tempfile.mkdtemp(); shutil.copy(FONT, os.path.join(work, "f.ttf"))
    cap = cv2.VideoCapture(clips[0]); size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    for r, c in zip(R, clips):
        n = int(cv2.VideoCapture(c).get(cv2.CAP_PROP_FRAME_COUNT))
        if n != r["b"] - r["a"] + 1: raise SystemExit(f"s{r['n']:02d}: the plan says frames {r['a']}-{r['b']} = {r['b'] - r['a'] + 1} frames, its clip has {n}: render the shot again")
    caps = captions(words, R[0]["a"] / FPS) if words else []
    for k, c in enumerate(caps): open(os.path.join(work, f"c{k:03d}.txt"), "w", encoding="utf-8").write(c[2])
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for c in clips: cmd += ["-i", os.path.abspath(c)]
    if voice: cmd += ["-ss", f"{R[0]['a'] / FPS:.4f}", "-i", os.path.abspath(voice)]
    open(os.path.join(work, "graph.txt"), "w", encoding="utf-8").write(graph(R, size, caps))      # from a file: 24 shots + captions overflow the Windows command line
    cmd += ["-/filter_complex", "graph.txt", "-map", "[out]"] + (["-map", f"{len(clips)}:a", "-c:a", "aac"] if voice else [])
    subprocess.run(cmd + ["-frames:v", str(total), "-t", f"{total / FPS:.4f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.abspath(out)], check=True, cwd=work)
    shutil.rmtree(work); return total


def frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, im = cap.read()
        if not ok: return out
        out.append(im)


def join_strips(R, F, folder):
    """every frame through each join, two frames either side, side by side: to look at before the clip is shown"""
    os.makedirs(folder, exist_ok=True)
    for r in R[1:]:
        a = r["a"] - R[0]["a"]; tiles = []
        for f in range(max(0, a - 2), min(len(F), a + r["fade"] + 2)):
            t = cv2.resize(F[f], (216, 384)); cv2.rectangle(t, (0, 0), (216, 26), (0, 0, 0), -1)
            cv2.putText(t, f"f{f + R[0]['a']}", (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(t)
        cv2.imwrite(os.path.join(folder, f"join_s{r['n']:02d}.jpg"), np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 90])


def motion_report(R, F):
    """what the eye would catch in the joined clip, found by measuring how far the picture shifts from each frame to
    the next (pixels at 270 x 480): a frame that stands still between two moving ones, and a move that is fast and
    then dead within one frame. Frames within 10 of a join are left out (a join may stop a move). -> lines of plain words"""
    g = [cv2.cvtColor(cv2.resize(f, (270, 480)), cv2.COLOR_BGR2GRAY) for f in F]; a0 = R[0]["a"]
    m = [float(np.median(np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(g[i], g[i + 1], None, 0.5, 4, 25, 3, 7, 1.5, 0), -1, 0)))) for i in range(len(g) - 1)]
    ends = [r["a"] - a0 for r in R] + [r["b"] - a0 for r in R]; near = lambda i: any(abs(i - e) <= 10 for e in ends); out = []
    for i in range(1, len(m) - 1):
        if m[i] < 0.05 and m[i - 1] > 0.6 and m[i + 1] > 0.6 and not near(i): out.append(f"frame {i + 1 + a0}: the picture stands still for one frame inside a move ({m[i - 1]:.1f}, {m[i]:.1f}, {m[i + 1]:.1f})")
        if m[i - 1] > 4 and m[i] < 0.35 * m[i - 1] and m[i + 1] < 0.5 * m[i - 1] and not near(i): out.append(f"frame {i + 1 + a0}: a move stops dead ({m[i - 1]:.1f} then {m[i]:.1f}): it should slow over several frames")
    return out


def main(film, final=False, nocaps=False):
    bad = plan.problems(film)
    if bad: raise SystemExit("the plan is not fit to join:\n  " + "\n  ".join(bad))
    d = os.path.join(plan.FILMS, film); R = plan.rows(film); clips = [os.path.join(d, "out", "final" if final else "", f"s{r['n']:02d}.mp4") for r in R]
    for c in clips:
        if not os.path.exists(c): raise SystemExit("not rendered yet: " + c)
    out = os.path.join(d, "out", ("FINAL" if final else "BLOCKED") + ("_nocaps" if nocaps else "") + ".mp4")
    words = [] if nocaps else json.load(open(os.path.join(d, "words.json"), encoding="utf-8"))      # --nocaps: the voice only, no burned captions (for the upload)
    total = run(R, clips, out, os.path.join(d, "voice.wav"), words)
    F = frames(out)
    if len(F) != total: raise SystemExit(f"the joined clip has {len(F)} frames, the plan {total}")
    join_strips(R, F, os.path.join(d, "out", "final", "joins") if final else os.path.join(d, "out", "joins"))
    for line in motion_report(R, F) or ["no still frame inside a move, no move that stops dead"]: print("MOTION", line)
    print(f"JOINED {out}  {total} frames = {total / FPS:.1f} s, {len(R)} shots: " + ", ".join(f"s{r['n']:02d} {r['kind']}{' ' + str(r['fade']) if r['fade'] else ''}" for r in R))


def selfcheck():
    """plain colour clips joined by a hard cut, a cross-fade, a wipe and a wipe from the top; the colours of the frames are checked"""
    work = tempfile.mkdtemp(); cols = [(200, 40, 40), (40, 200, 40), (40, 40, 200), (200, 200, 40), (40, 200, 200)]; spans = [(0, 19), (20, 49), (40, 69), (60, 89), (80, 109)]
    R = [dict(n=i + 1, a=a, b=b, kind=k, fade=n) for i, ((a, b), (k, n)) in enumerate(zip(spans, [("open", 0), ("cut", 0), ("fade", 10), ("wipe", 10), ("wipe", 10)]))]
    R[4]["side"] = "top"
    clips = []
    for i, (r, c) in enumerate(zip(R, cols)):
        p = os.path.join(work, f"c{i}.mp4"); clips.append(p)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{c[0]:02x}{c[1]:02x}{c[2]:02x}:s=180x320:r={FPS}", "-frames:v", str(r["b"] - r["a"] + 1), "-pix_fmt", "yuv420p", p], check=True)
    out = os.path.join(work, "j.mp4"); total = run(R, clips, out); F = frames(out); ok = len(F) == total == 110
    near = lambda px, c: all(abs(int(px[2 - k]) - c[k]) < 30 for k in range(3))      # cv2 is BGR
    mid = lambda f: F[f][160, 90]
    checks = [("19 is the first clip", near(mid(19), cols[0])), ("20 is the second: a hard cut", near(mid(20), cols[1])), ("39 is still the second", near(mid(39), cols[1])),
              ("45 is a mix of the second and the third", not near(mid(45), cols[1]) and not near(mid(45), cols[2])), ("50 is the third", near(mid(50), cols[2])),
              ("65, mid-wipe: the right side is the fourth, the left still the third", near(F[65][160, 170], cols[3]) and near(F[65][160, 10], cols[2])), ("70 is the fourth", near(mid(70), cols[3])),
              ("85, mid-wipe from the top: the top is the fifth, the bottom still the fourth", near(F[85][20, 90], cols[4]) and near(F[85][300, 90], cols[3])), ("95 is the fifth", near(mid(95), cols[4]))]
    for name, good in checks: print(("ok   " if good else "FAIL ") + name)
    shutil.rmtree(work); print("JOIN_SELFCHECK_OK" if ok and all(g for _, g in checks) else f"JOIN_SELFCHECK_FAIL ({len(F)} frames of {total})")
    return ok and all(g for _, g in checks)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "--selfcheck" or "--selfcheck" in sys.argv: sys.exit(0 if selfcheck() else 1)
    main(sys.argv[1], "--final" in sys.argv, "--nocaps" in sys.argv)
