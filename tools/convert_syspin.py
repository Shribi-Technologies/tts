"""Turn a SYSPIN / Coqui VITS voice into the small ONNX format the engine uses.

    build\\venv\\Scripts\\python tools\\convert_syspin.py build\\syspin_hi_female voices\\hi_IN-syspin_female.onnx hi

Needs torch, coqui-tts and onnx (a separate environment; the engine itself does not use them).
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from TTS.tts.configs.vits_config import VitsConfig
from TTS.tts.models.vits import Vits

PARTS = ("text_encoder.", "duration_predictor.", "flow.", "waveform_decoder.")


def main(src: str, dest: str, language: str) -> None:
    cfg = VitsConfig()
    cfg.load_json(str(Path(src) / "config.json"))
    model = Vits.init_from_config(cfg)
    weights = {k: torch.from_numpy(v.copy()) for k, v in np.load(Path(src) / "generator.npz").items()}
    missing, unexpected = model.load_state_dict(weights, strict=False)
    missing = [k for k in missing if k.startswith(PARTS)]
    if missing or unexpected:
        raise SystemExit(f"weights do not fit: missing {missing[:5]}, unexpected {unexpected[:5]}")
    model.eval()
    model.export_onnx(output_path=dest, verbose=False)

    chars = model.tokenizer.characters
    a = model.args
    config = {
        "language": language,
        "audio": {"sample_rate": cfg.audio.sample_rate},
        "phoneme_type": "characters",
        "phoneme_id_map": {c: chars.char_to_id(c) for c in chars.vocab if len(c) == 1},
        "blank_id": chars.blank_id,
        "num_speakers": 1,
        # These voices garble the first sound of a sentence. Starting after a mark and using less noise than the
        # training default (0.667 / 0.8) fixed most of it when checked with speech recognition.
        "lead_in": "। ",
        "inference": {"noise_scale": 0.33, "length_scale": a.length_scale, "noise_w": 0.3},
    }
    Path(f"{dest}.json").write_text(json.dumps(config, ensure_ascii=False, indent=1), encoding="utf8")
    print("wrote", dest, Path(dest).stat().st_size >> 20, "MB,", len(config["phoneme_id_map"]), "characters")


if __name__ == "__main__":
    main(*sys.argv[1:4])
