"""THE SHOT PLAN AS DATA. The plan is written once, in films/<name>/STORYBOARD.md (../SKILL.md step 2), and everything
else reads it from there: a shot file takes its frames from it (film.open_shot), join.py takes the joins, beside.py
the reference row. Plain Python, no Blender.

A shot's row in STORYBOARD.md, eight cells:
    | s01 | 0-55 | the words spoken | what is shown, what moves | the camera | WHY | joins the shot before by | follows |
  frames  the FILM frames the shot covers, first-last, both counted (30 a second).
  joins   starts with one of:  opens the film  /  hard cut  /  cross-fade N  /  wipe N   (N = frames), then the reason.
          A wipe may say where the new picture comes from: wipe 4 from the top (or the bottom, the left, the right;
          the right if nothing is said). The lens rising over a wall is a wipe from the top.
          Two shots joined softly SHARE those N frames: the next shot starts N frames before this one ends, and both
          are rendered there. A hard cut: the next shot starts on the frame after this one's last.
  follows what the shot is built on. A shot is designed for THIS story first (user 2026-11-22: "the reference taking part
          is allowed but i dont think the entire video should be built by it"). So the cell is one of
              own                                        the film's own shot
              own, borrows <what> from Video rNN         its own, with one part taken from a reference row
              Video rNN                                  the row's shot, whole (rare)
          A named row is put beside the shot by beside.py (short names: top of ../board/WHY.md).
Rows of a hook option are written h1, h2, ... and are not read here; the picked hook becomes the s rows.

    python plan.py <film>          prints the shots and every problem (an empty cell, frames that do not fit the join,
                                   a reference row that does not exist, too many hard cuts)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS = os.path.abspath(os.path.join(HERE, "..", "..", "films"))
BOARD = os.path.abspath(os.path.join(HERE, "..", "board"))
REFS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "cartoon-short", "Reference videos (2 channels)"))      # read only
FPS = 30
CELLS = ("shot", "frames", "words", "shown", "camera", "why", "joins", "follows")
_JOIN = re.compile(r"^(opens the film|hard cut|cross-fade\s+(\d+)|wipe\s+(\d+))\b", re.I)


def rows(film):
    """the shots of the plan, in order: dicts with the eight cells, n, a, b, kind ('open', 'cut', 'fade', 'wipe') and
    fade (frames shared with the shot before)"""
    out = []
    for line in open(os.path.join(FILMS, film, "STORYBOARD.md"), encoding="utf-8"):
        m = re.match(r"^\|\s*s(\d\d)\s*\|", line)
        if not m: continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]; r = dict(zip(CELLS, c + [""] * 8)); r["n"] = int(m.group(1)); r["cells"] = len(c)
        f = re.match(r"^(\d+)\s*-\s*(\d+)$", r["frames"]); r["a"], r["b"] = (int(f.group(1)), int(f.group(2))) if f else (None, None)
        j = _JOIN.match(r["joins"]); word = j.group(1).lower() if j else ""
        r["kind"] = "open" if word.startswith("opens") else "cut" if word.startswith("hard") else "fade" if word.startswith("cross") else "wipe" if word else None
        r["fade"] = int(j.group(2) or j.group(3) or 0) if j else 0
        ref = re.search(r"([A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)? r\d\d)", r["follows"]); r["ref"] = ref.group(1) if ref else None
        side = re.match(r"^wipe\s+\d+\s+from\s+the\s+(top|bottom|left|right)", r["joins"], re.I); r["side"] = side.group(1).lower() if side else "right"
        out.append(r)
    return out


def ref_row(name):
    """'Mine r01' -> the reference row: its video file, first and last frame, measured camera and words"""
    m = re.match(r"^(.+?)\s+r(\d+)", name.strip())
    if not m: raise ValueError(f"not a reference row: {name!r} (write it 'Video rNN')")
    short = {}
    for line in open(os.path.join(BOARD, "WHY.md"), encoding="utf-8"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) == 4 and "---" not in line and c[0] != "short name":
            for k in (0, 2):
                if c[k]: short[re.sub(r"\s*\(.*\)", "", c[k]).lower()] = c[k + 1]
    slug = short.get(m.group(1).lower())
    if not slug: raise ValueError(f"no reference video is called {m.group(1)!r} (short names: top of board/WHY.md)")
    row = next((r for r in json.load(open(os.path.join(BOARD, "shots", slug + ".json"), encoding="utf-8")) if r["id"] == f"r{int(m.group(2)):02d}"), None)
    if not row: raise ValueError(f"{m.group(1)} has no row r{int(m.group(2)):02d}")
    key = lambda p: re.sub(r"[^a-z0-9]+", "_", os.path.splitext(p)[0].lower()).strip("_")[:40]
    video = next((os.path.join(REFS, p) for p in os.listdir(REFS) if key(p) == slug), None)
    return dict(name=f"{m.group(1)} r{int(m.group(2)):02d}", slug=slug, video=video, a=row["a"], b=row["b"], cam=row["cam"], said=row["said"], how=row["how"])


def problems(film):
    """everything that makes the plan unfit to build from, as lines of plain words (empty = fit)"""
    R, bad = rows(film), []
    if not R: return ["STORYBOARD.md has no shot rows (a row starts | s01 | ...)"]
    for i, r in enumerate(R):
        s = f"s{r['n']:02d}"
        if r["cells"] != 8 or any(not r[c] for c in CELLS): bad.append(f"{s}: a row has eight cells and none is empty ({', '.join(c for c in CELLS if not r[c]) or str(r['cells']) + ' cells'})")
        if r["a"] is None or r["b"] <= r["a"]: bad.append(f"{s}: frames must be first-last, like 0-55"); continue
        if r["n"] != i + 1: bad.append(f"{s}: shots are numbered in order (this is row {i + 1})")
        if r["kind"] is None: bad.append(f"{s}: the joins cell starts with 'opens the film', 'hard cut', 'cross-fade N' or 'wipe N'")
        elif i == 0 and r["kind"] != "open": bad.append(f"{s}: the first shot's joins cell is 'opens the film'")
        elif i and r["kind"] == "open": bad.append(f"{s}: only the first shot opens the film")
        elif i and R[i - 1]["b"] is not None:
            want = R[i - 1]["b"] + 1 - r["fade"]
            if r["kind"] != "cut" and r["fade"] < 2: bad.append(f"{s}: a soft join needs its length in frames (cross-fade 9)")
            elif r["a"] != want: bad.append(f"{s}: joined by '{r['joins'].split(',')[0]}' it must start on frame {want} (s{R[i - 1]['n']:02d} ends on {R[i - 1]['b']}), not {r['a']}")
            elif r["fade"] >= min(r["b"] - r["a"], R[i - 1]["b"] - R[i - 1]["a"]): bad.append(f"{s}: the join is as long as a whole shot")
        if r["ref"]:
            try: ref_row(r["ref"])
            except ValueError as e: bad.append(f"{s}: {e}")
        elif not r["follows"].lower().startswith("own"): bad.append(f"{s}: the last cell is 'own', 'own, borrows ... from Video rNN' or 'Video rNN'")
    cuts = sum(r["kind"] == "cut" for r in R)
    if cuts > max(1, round((len(R) - 1) / 4)): bad.append(f"{cuts} hard cuts in {len(R) - 1} joins: the references have about 1 in 9 (board/CAMERA.md point 7); each needs its reason from WHY.md section 3")
    return bad


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    for r in rows(sys.argv[1]): print(f"s{r['n']:02d}  f{r['a']}-{r['b']}  {r['kind'] or '?'}{' ' + str(r['fade']) if r['fade'] else ''}  {r['ref'] or 'own'}  | {r['words']}")
    bad = problems(sys.argv[1]); print("PLAN_OK" if not bad else "PLAN_FAIL\n  " + "\n  ".join(bad)); sys.exit(1 if bad else 0)
