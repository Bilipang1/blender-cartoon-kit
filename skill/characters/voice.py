"""A voice-over's talking track: which mouth a speaking character shows on every frame.

A port of the approved engine's lip sync (cartoon-short/src/engine/mouth.ts, motion study r2), same rules:
  - mouths change only inside a word and are shut between words; each mouth is held 2-4 frames;
  - a word's vowel groups share its frames equally, one mouth per group: round O for o / u sounds, the teeth band for
    e / i sounds in a hissy word (s, z, c, t), otherwise open by how loud that moment is (a-sounds open wider);
  - lips pressed shut on the first frame of a word starting with m, b or p;
  - a stressed word (7 frames or longer) gets the head's accent pop.
Needs the voice as a .wav and its word timings as whisper JSON [{"w": word, "s": start s, "e": end s}, ...].

    v = Voice("voice.wav", "words.json")
    a, b = v.find("a wooden box")          # the frames of those words in the voice
    v.line(a, b)                           # one mouth level per frame: 0 shut, 1 small, 2 mid, 3 wide, 4 round O, 5 teeth

No Blender in this file: motions.say_voice() puts the track on a character.
Check: python voice.py <voice.wav> <words.json> [the engine's MOUTH string file, to compare loudness]
"""
import json, math, re, sys, wave
import numpy as np

FPS = 30
CUTS = (0.033, 0.126, 0.36)     # a frame's loudness (share of the voice's loud level) where the mouth steps 0 > 1 > 2 > 3; set against the engine's Bell track (the check below)


def loudness(wav, fps=FPS):
    """how loud each frame of the voice is, 0 (silent) to 3 (loud)"""
    with wave.open(wav, "rb") as w:
        n, ch, width, rate = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        x = np.frombuffer(w.readframes(n), dtype={1: np.uint8, 2: np.int16, 4: np.int32}[width]).astype(np.float64)
    if width == 1: x -= 128.0
    x = x.reshape(-1, ch).mean(axis=1); step = rate / fps
    rms = np.array([math.sqrt(float(np.mean(x[int(i * step):int((i + 1) * step)] ** 2)) or 0.0) for i in range(int(len(x) / step))])
    rel = rms / (np.percentile(rms, 95) or 1.0)
    return [int(sum(r > c for c in CUTS)) for r in rel]


class Voice:
    def __init__(self, wav, words, fps=FPS):
        self.wav, self.fps, self.loud = wav, fps, loudness(wav, fps)
        rnd = lambda v: math.floor(v + 0.5)
        self.words = [dict(w=x["w"], a=rnd(x["s"] * fps) - 1, b=rnd(x["e"] * fps), lip=bool(re.match(r"[mbp]", x["w"].strip(), re.I)),
                           v=re.findall(r"[aeiouy]+", x["w"].lower()) or ["a"], end=bool(re.search(r"[,.?!]$", x["w"].strip())), hiss=bool(re.search(r"[szct]", x["w"], re.I)))
                      for x in (json.load(open(words, encoding="utf-8")) if isinstance(words, str) else words)]
        for w in self.words: w["stress"] = w["b"] - w["a"] >= 7

    def _loud(self, f): return self.loud[max(0, min(len(self.loud) - 1, f))] if self.loud else 0

    def viseme(self, f, a, b):
        """the mouth on voice frame f for a character speaking the words between frames a and b (None outside a..b)"""
        if f < a or f >= b: return None
        w = next((x for x in self.words if x["a"] <= f < x["b"]), None)
        if not w: return 0
        lip = 1 if w["lip"] else 0
        if lip and f < w["a"] + 1: return 0
        n = len(w["v"]); slot = max(2, max(1, w["b"] - w["a"] - lip) // n)
        g = f - w["a"] - lip; i = min(n - 1, g // slot)
        if slot >= 4 and i < n - 1 and g - i * slot == slot - 1: return 1      # a small in-between mouth joins two shapes
        grp, loud = w["v"][i], self._loud(w["a"] + i * slot + 1)
        if re.match(r"(o|u|oo|ou|ow|ue)", grp): return 4
        if re.fullmatch(r"(ee|e|i|ea|ie|y)", grp) and w["hiss"]: return 5
        return max(2, min(3, loud)) if "a" in grp else max(1, min(2, loud))

    def line(self, a, b): return [self.viseme(f, a, b) or 0 for f in range(a, b)]

    def stressed(self, a, b): return [w["a"] for w in self.words if a - 1 <= w["a"] < b and w["stress"]]

    def find(self, text, after=0):
        """the voice frames (a, b) of the first run of words that says `text` (letters only, any case), from frame `after` on"""
        key = lambda s: re.sub(r"[^a-z0-9']", "", s.lower()); want = [key(t) for t in text.split() if key(t)]
        for i in range(len(self.words) - len(want) + 1):
            if self.words[i]["a"] >= after - 1 and [key(w["w"]) for w in self.words[i:i + len(want)]] == want:
                return max(0, self.words[i]["a"]), self.words[i + len(want) - 1]["b"]
        raise ValueError(f"the voice never says: {text!r}")


if __name__ == "__main__":
    v = Voice(sys.argv[1], sys.argv[2]); print(len(v.loud), "frames,", len(v.words), "words")
    a, b = v.words[0]["a"] + 1, v.words[min(8, len(v.words) - 1)]["b"]
    print(" ".join(w["w"] for w in v.words[:9])); print("".join(str(x) for x in v.line(max(0, a - 1), b)))
    if len(sys.argv) > 3:      # compare the loudness track with the engine's own for the same voice
        eng = re.search(r'"([0-3]+)"', open(sys.argv[3], encoding="utf-8").read()).group(1); n = min(len(eng), len(v.loud))
        same = sum(int(eng[i]) == v.loud[i] for i in range(n)); near = sum(abs(int(eng[i]) - v.loud[i]) <= 1 for i in range(n))
        print(f"loudness vs the engine: {100 * same / n:.0f} % of frames equal, {100 * near / n:.0f} % within one step ({n} frames)")
