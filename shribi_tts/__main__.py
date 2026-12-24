"""Command line: python -m shribi_tts "नमस्ते" -o hello.wav"""
import argparse
import sys
import time

from . import Engine, TTSError, audio


def main() -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf8")
    p = argparse.ArgumentParser(prog="shribi_tts", description="Offline Hindi and Indian-language text-to-speech")
    p.add_argument("text", nargs="?", help="text to speak (or use --file, or pipe it in)")
    p.add_argument("-f", "--file", help="read the text from a UTF-8 file")
    p.add_argument("-o", "--output", default="output.wav")
    p.add_argument("-v", "--voice")
    p.add_argument("-l", "--language", help="hi, mr, gu, bn, ta, te, kn, ml (default: detected from the script)")
    p.add_argument("-s", "--speaker", type=int, default=0)
    p.add_argument("--pace", type=float, default=1.0)
    p.add_argument("--pitch", type=float, default=0.0, help="semitones, -6 to 6")
    p.add_argument("--sample-rate", type=int)
    p.add_argument("--list", action="store_true", help="show installed voices")
    a = p.parse_args()
    engine = Engine()
    if a.list:
        for v in engine.voices():
            print(f"{v['id']:15} {v['language_name']:10} {v.get('gender', 'mixed'):7} speakers={v['speakers']:<3} "
                  f"{v['license']} (commercial: {v['commercial']})")
        return 0
    text = a.text or (open(a.file, encoding="utf-8-sig").read() if a.file else sys.stdin.read())
    try:
        t = time.perf_counter()
        out = engine.synthesize(text, voice=a.voice, language=a.language, speaker=a.speaker, pace=a.pace,
                                pitch=a.pitch, sample_rate=a.sample_rate)
    except TTSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    with open(a.output, "wb") as f:
        f.write(audio.wav(out.samples, out.rate))
    print(f"{a.output}: {len(out.samples) / out.rate:.1f}s of audio in {time.perf_counter() - t:.1f}s\nSpoken as: {out.text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
