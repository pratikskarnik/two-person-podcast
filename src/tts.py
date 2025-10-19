import io
import os
import wave
from typing import Dict
from pydub import AudioSegment
from piper import PiperVoice, SynthesisConfig

# simple in-memory cache of loaded voices
_VOICE_CACHE: Dict[str, PiperVoice] = {}


def _get_voice(model_path: str) -> PiperVoice:
    use_cuda = os.getenv("PIPER_USE_CUDA", "false").lower() in ("1", "true", "yes")
    # Strip quotes that may be present in .env (e.g., "C:\\path\\model.onnx")
    model_path = model_path.strip().strip("'\"")
    key = f"{model_path}::cuda={use_cuda}"
    voice = _VOICE_CACHE.get(key)
    if voice is None:
        if not os.path.isfile(model_path):
            raise FileNotFoundError(f"Piper model not found: {model_path}")
        voice = PiperVoice.load(model_path, use_cuda=use_cuda)
        _VOICE_CACHE[key] = voice
    return voice


def _resolve_voice_model(language_code: str, voice_name: str, speaker: str | None = None) -> str:
    candidate = (voice_name or "").strip().strip("'\"")
    if candidate and os.path.isfile(candidate):
        return candidate
    lc = (language_code or "").lower()
    sp = (speaker or "").upper()
    if lc.startswith("hi"):
        if sp == "A":
            envp = os.getenv("PIPER_VOICE_HI_A", "").strip().strip("'\"")
            if envp and os.path.isfile(envp):
                return envp
        if sp == "B":
            envp = os.getenv("PIPER_VOICE_HI_B", "").strip().strip("'\"")
            if envp and os.path.isfile(envp):
                return envp
        # Fallback single Hindi voice
        envp = os.getenv("PIPER_VOICE_HI", "").strip().strip("'\"")
        if envp and os.path.isfile(envp):
            return envp
    if lc.startswith("en"):
        if sp == "A":
            envp = os.getenv("PIPER_VOICE_EN_A", "").strip().strip("'\"")
            if envp and os.path.isfile(envp):
                return envp
        if sp == "B":
            envp = os.getenv("PIPER_VOICE_EN_B", "").strip().strip("'\"")
            if envp and os.path.isfile(envp):
                return envp
        # Fallback single English voice
        envp = os.getenv("PIPER_VOICE_EN", "").strip().strip("'\"")
        if envp and os.path.isfile(envp):
            return envp
    return candidate


def synthesize_to_mp3_bytes(
    text: str,
    language_code: str,
    voice_name: str,
    speaker: str | None = None,
    speaking_rate: float = 1.0,
    pitch: float = 0.0,
) -> bytes:
    """
    Piper-backed synthesis using Python API.
    - voice_name: path to Piper .onnx model
    - speaking_rate: mapped to Piper length_scale (inverse). length_scale = clamp(1/speaking_rate, 0.5..2.5)
    Returns MP3 bytes.
    """
    model_path = _resolve_voice_model(language_code, voice_name, speaker=speaker)
    voice = _get_voice(model_path)

    # Map speaking_rate (e.g., 0.5 slow, 2.0 fast) to Piper length_scale (higher = slower)
    try:
        sr = float(speaking_rate)
        sr = 0.1 if sr <= 0 else sr
        length_scale = max(0.5, min(2.5, 1.0 / sr))
    except Exception:
        length_scale = 1.0

    syn_cfg = SynthesisConfig(
        length_scale=length_scale,
        # volume: keep default (1.0). You can expose via env/UI if needed.
        # noise_scale / noise_w_scale default to 0.667/0.8 typically; leaving defaults.
    )

    # Write WAV to an in-memory buffer using wave module
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        voice.synthesize_wav(text, wav_file, syn_config=syn_cfg)
    wav_bytes = buf.getvalue()

    # Convert WAV -> MP3 in-memory
    seg = AudioSegment.from_file(io.BytesIO(wav_bytes), format="wav")
    out_buf = io.BytesIO()
    seg.export(out_buf, format="mp3", bitrate="192k")
    return out_buf.getvalue()
