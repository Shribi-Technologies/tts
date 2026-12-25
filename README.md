# Shribi TTS

Ownership, dependencies, using your own voice and the app structure are explained in [info.readme](info.readme). Training a voice is in [train_models.readme](train_models.readme).

Offline text-to-speech for Hindi, Marathi, Gujarati, Bengali, Tamil, Telugu, Kannada and Malayalam.
It runs on a normal CPU, needs no API key, and reads the text Indian apps really contain: Hinglish, ₹ amounts in
lakh and crore, dates, times, phone numbers and OTPs.

## Start

```powershell
.\setup.cmd -Hindi     # first time only (without -Hindi: skips the two SYSPIN Hindi voices)
.\run.cmd              # web page and API on http://localhost:8020
```

Command line:

```powershell
.venv\Scripts\python -m shribi_tts "आपकी booking confirm हो गई है, कुल ₹12,500" -o hello.wav
.venv\Scripts\python -m shribi_tts --list
```

Python:

```python
from shribi_tts import Engine, audio
out = Engine().synthesize("नमस्ते", voice="hi-asha", pace=1.1)
open("hello.wav", "wb").write(audio.wav(out.samples, out.rate))
```

## How it works

```
text -> normalize.py -> split into sentences -> ONNX voice (VITS) -> loudness, pitch, sample rate -> audio
```

| Input | Read as |
|---|---|
| `₹1,25,000.50` | एक लाख पच्चीस हज़ार रुपये और पचास पैसे |
| `15/08/2025` (day first) | पंद्रह अगस्त दो हज़ार पच्चीस |
| `10:30 AM` | सुबह साढ़े दस बजे |
| `OTP 4829` | ओटीपी चार आठ दो नौ |
| `aap kaise hain?` | आप कैसे हैं? |

English words are written in the voice's own script by sound, because these voices were not trained on Roman letters.
Each voice has a `tone` curve in `shribi_tts/voices.json`: small corrections in dB that bring it closer to the average
sound of human speech, so it is less muffled or hissy.

To fix how a word is said, add names and cities to `shribi_tts/names.py`, and other words to `ENGLISH` or `ROMAN_HINDI` in `shribi_tts/langdata.py`.

## API

`POST /v1/tts` returns audio. `POST /v1/tts/stream` sends raw audio sentence by sentence.

| Field | Default | Notes |
|---|---|---|
| `text` | required | up to 5000 characters; `[pause 500ms]` adds silence |
| `voice` | best for the language | ids from `GET /v1/voices` |
| `language` | from the script | hi, mr, gu, bn, ta, te, kn, ml. Marathi must be named, since it shares its script with Hindi |
| `speaker` | 0 | the `*-google` voices contain several speakers |
| `pace` / `pitch` / `volume` | 1 / 0 / 1 | 0.5 to 2 / -6 to 6 semitones / 0 to 2 |
| `expressiveness` | 1 | 0 = flat and repeatable, 1.5 = more variation |
| `sample_rate` | the voice's own | 8000 to 48000 |
| `format` | `wav` | `wav`, `pcm`, `mulaw`, `alaw` (use 8000 Hz `mulaw` for phone calls) |

Also available:

- `POST /text-to-speech` accepts Sarvam's request and returns Sarvam's response. Sarvam speaker names use the default voice.
- `POST /v1/audio/speech` does the same for OpenAI's API (wav and pcm only).
- `POST /v1/normalize` shows how a text will be read.

The server listens on this computer only. Before opening it to a network (`.\run.ps1 -BindHost 0.0.0.0`), set
`SHRIBI_TTS_API_KEY`; clients then send it as `Authorization: Bearer ...` or `api-subscription-key`. The web page does not
send a key, so it works only without one. `SHRIBI_TTS_THREADS` sets the CPU threads per request (default 6).

## Voices and licences

| Voice | Licence | Commercial use |
|---|---|---|
| `hi-asha`, `hi-arjun` (SYSPIN, IISc) | MIT | yes |
| `bn/gu/kn/ml/mr/ta/te-google` (Piper) | CC BY-SA 4.0 | yes, with credit |
| `hi-rohan` (Piper, IIT Madras data) | IITM licence | read the licence first |
| `hi-priyamvada`, `hi-pratham` (Piper) | CC BY-NC-SA 4.0 | **no** |

`hi-asha` and `hi-arjun` are names chosen for this project. The engine uses espeak-ng through `piper-tts`, which is GPL-3.0:
running it as a service is fine, but if you distribute the program, the GPL applies to it.

## Adding a voice

- **Your own fine-tuned Piper voice:** put `name.onnx` and `name.onnx.json` in `voices/`, and list it in
  `voices/custom_voices.json` using the format of `shribi_tts/voices.json`. Training needs a GPU and about an hour or more of
  clean recordings by a speaker who has agreed to it; see the
  [Piper training guide](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/TRAINING.md).
- **Other SYSPIN voices** (Bhojpuri, Maithili, Magahi, Chhattisgarhi and more): `tools/fetch_generator.py`, then
  `tools/convert_syspin.py`. A new language also needs an entry in `langdata.py`.

## Limits

- Quality is that of small, fast CPU voices. It is clear, but less natural than Sarvam Bulbul. There is no voice cloning
  and there are no emotion styles.
- Punjabi, Odia, Assamese and Urdu are not included yet.
- The number, date and time wording outside Hindi was written without a native speaker's review.

## Tests

```powershell
.venv\Scripts\python -m pip install pytest
.venv\Scripts\python -m pytest
```
