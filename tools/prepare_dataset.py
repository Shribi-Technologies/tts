"""Check recordings and write the metadata.csv that Piper training reads.

    .venv\\Scripts\\python tools\\prepare_dataset.py dataset hi

Needs dataset/raw.csv (one line per recording:  0001.wav|what was said) and dataset/wavs/.
Writes dataset/metadata.csv with the text spelled out the way the engine speaks it. Bad recordings are left out and listed.
"""
import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shribi_tts import normalize  # noqa: E402


def problem(path: Path, text: str) -> tuple[str, float]:
    """(what is wrong or "", length in seconds)"""
    if not text:
        return "no text", 0
    if not path.is_file():
        return "file not found", 0
    try:
        with wave.open(str(path)) as w:
            rate, channels, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            data = w.readframes(n)
    except (wave.Error, EOFError) as e:
        return f"not a normal WAV file ({e})", 0
    sec = n / rate
    if channels != 1 or width != 2 or rate < 22050:
        return f"must be mono, 16-bit, 22050 Hz or more (is {channels} channel, {width * 8}-bit, {rate} Hz)", sec
    if not 1 <= sec <= 15:
        return f"length {sec:.1f}s; keep it between 1 and 15 seconds", sec
    x = np.abs(np.frombuffer(data, "<i2").astype(np.float32) / 32768)
    if (x > 0.995).mean() > 0.0005:
        return "too loud, the sound is clipped", sec
    if x.max() < 0.05:
        return "too quiet", sec
    speed = len(re.sub(r"\W", "", text)) / sec
    if not 3 <= speed <= 30:
        return f"text and audio do not seem to match ({speed:.0f} letters a second)", sec
    return "", sec


def main(folder: str, language: str) -> int:
    root = Path(folder)
    good, bad, total, seen = [], [], 0.0, set()
    for number, line in enumerate((root / "raw.csv").read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        name, _, text = (p.strip() for p in line.partition("|"))
        text = normalize(text, language).replace("|", " ").replace("\n", " ")
        why, sec = ("listed twice", 0) if name in seen else problem(root / "wavs" / name, text)
        seen.add(name)
        if why:
            bad.append(f"  line {number}, {name}: {why}")
        else:
            good.append(f"{name}|{text}")
            total += sec
    (root / "metadata.csv").write_text("\n".join(good) + "\n", encoding="utf8", newline="\n")
    print(f"{len(good)} good recordings, {total / 3600:.2f} hours -> {root / 'metadata.csv'}")
    if bad:
        print(f"{len(bad)} left out:", *bad, sep="\n")
    if total < 3600:
        print("Less than 1 hour: enough to try the steps, not for a good voice.")
    return 0 if good else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
