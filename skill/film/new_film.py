"""START A NEW FILM from a voice-over and its script (tutorial step 6: "I just give Claude the audio file ... and tell it
to make the video using the skill").

    python new_film.py <name> <voice file> [script.txt]

Makes blender-short/films/<name>/ with
    voice.wav     the voice-over (any audio file is converted)
    words.json    every spoken word with its start and end in seconds (found by listening: faster-whisper)
    script.txt    the script (a copy; without one, the heard words are used)
    BEATS.md      one row per sentence: the film frames it runs over (30 a second) and the frame of each word.
                  The storyboard and every shot are timed from this table.
Nothing else is made here: the storyboard comes next (see ../SKILL.md).
"""
import json, os, re, shutil, subprocess, sys

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))


def main(name, voice, script=None):
    d = os.path.abspath(os.path.join(HERE, "..", "..", "films", name)); os.makedirs(d, exist_ok=True)
    wav = os.path.join(d, "voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ac", "1", "-ar", "44100", wav], check=True)
    from faster_whisper import WhisperModel
    import numpy as np                                      # the sound is decoded here (ffmpeg) and handed over as numbers: this PC's faster-whisper cannot open files itself
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], check=True, capture_output=True).stdout
    segs, _ = WhisperModel("medium.en", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.float32), word_timestamps=True)
    words, heard = [], []
    for s in segs:
        heard.append(s.text.strip())
        for w in s.words: words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    json.dump(words, open(os.path.join(d, "words.json"), "w"))
    text = open(script, encoding="utf-8").read() if script else " ".join(heard)
    open(os.path.join(d, "script.txt"), "w", encoding="utf-8").write(text)
    # the script's sentences, laid over the heard words in order (the script's spelling, the voice's timing)
    key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); i, rows = 0, []
    for sent in [s.strip() for s in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”])\s+", text) if s.strip()]:
        n = len([w for w in sent.split() if key(w)]); mine = words[i:i + n]; i += n
        if mine: rows.append((sent, mine))
    out = [f"# {name}: the beats", "", f"Voice: {words[-1]['e']:.1f} s = {round(words[-1]['e'] * FPS)} frames at {FPS} a second, {len(words)} words"
           + ("" if i == len(words) else f". CHECK: the script has {i} words, the voice {len(words)}: the rows below drift where they differ") + ".", "",
           "| beat | frames | sentence | word: frame |", "|---|---|---|---|"]
    for k, (sent, mine) in enumerate(rows, 1):
        out.append(f"| {k} | {round(mine[0]['s'] * FPS)}-{round(mine[-1]['e'] * FPS)} | {sent} | " + ", ".join(f"{w['w']} {round(w['s'] * FPS)}" for w in mine) + " |")
    open(os.path.join(d, "BEATS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("FILM_OK", d, f"{len(rows)} beats, {round(words[-1]['e'] * FPS)} frames")


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(*sys.argv[1:4])
