# Two-Person Podcast Generator (Python + Streamlit)

Generate a two-speaker podcast episode from a topic using Google Gemini for dialogue scripting and Piper (free, local) for Text-to-Speech.

## Features
- Enter a topic and style; auto-generate a two-person script in English or Hindi.
- Two voices per language: Speaker A and B can use different Piper models for English and for Hindi.
- Stitch, normalize, and export a single MP3.
- Listen and download in-browser; episodes saved to `episodes/`.

## Requirements
- Python 3.9+
- ffmpeg installed and available in PATH (Windows: download from ffmpeg.org)
- Piper binary and voice models:
  - Download Piper for Windows: https://github.com/rhasspy/piper/releases
  - Download two voice models (e.g., en_US-amy-low.onnx, en_US-ryan-low.onnx)
  - Google API (LLM only):
    - Gemini API key (`GEMINI_API_KEY`)

## Download Piper voice models via command
Run the downloader once per voice you need. From the project root:

```powershell
python -m piper.download_voices <voice-id>
```

Examples you can use (run each as a separate command):

```powershell
# English (Speaker A/B examples)
python -m piper.download_voices en_US-amy-low
python -m piper.download_voices en_US-ryan-low

# Hindi (Speaker A/B examples)
python -m piper.download_voices hi_IN-pratham-medium
python -m piper.download_voices hi_IN-rohan-medium
```

Notes:
- The command downloads model files (often `.onnx` or `.onnx.gz`). If you get `.onnx.gz`, decompress to `.onnx` before use.
- Place the resulting `.onnx` files under a folder like `voices/` and reference them via `.env` (`PIPER_VOICE_EN_A/B`, `PIPER_VOICE_HI_A/B`).

## Setup
1. Create and activate a virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill values. Important entries:
   - `GEMINI_API_KEY` -> your Gemini key
   - `TTS_LANGUAGE_CODE` -> `en-US` or `hi-IN` (controls LLM language and TTS voice selection)
   - Piper per-language, per-speaker voices (set paths to your `.onnx` files):
     - `PIPER_VOICE_EN_A`, `PIPER_VOICE_EN_B` (fallback: `PIPER_VOICE_EN`)
     - `PIPER_VOICE_HI_A`, `PIPER_VOICE_HI_B` (fallback: `PIPER_VOICE_HI`)
   - `PIPER_USE_CUDA` -> `true` to use GPU (requires `onnxruntime-gpu`)
4. Ensure `ffmpeg` is installed and accessible in PATH.

## Run
```
streamlit run app.py
```

## Notes
- Language selection: set `Language code` in the sidebar (`en-US` or `hi-IN`). The LLM writes the script in that language, and TTS selects voices accordingly.
- Voice resolution: if the `Voice A/B` fields in the UI are valid `.onnx` paths, they override env mapping. Otherwise, TTS selects by language and speaker via `PIPER_VOICE_EN_A/B` or `PIPER_VOICE_HI_A/B`.
- Speaking rate and pitch are applied in TTS. Episodes and metadata are stored under `episodes/`.
