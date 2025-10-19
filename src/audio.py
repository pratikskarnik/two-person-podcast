import io
from typing import List, Dict
from pydub import AudioSegment
from pydub.effects import normalize
from pydub.utils import which
from .tts import synthesize_to_mp3_bytes


def _assert_ffmpeg_available():
    if which("ffmpeg") is None or which("ffprobe") is None:
        raise RuntimeError(
            "ffmpeg/ffprobe not found in PATH. Install ffmpeg and restart your terminal.\n"
            "Windows quick tip: Download from https://ffmpeg.org/download.html or use winget: \n"
            "  winget install Gyan.FFmpeg\n"
            "Ensure ffmpeg.exe and ffprobe.exe are in your PATH."
        )


def build_episode_mp3(
    script: List[Dict],
    mp3_out_path: str,
    language_code: str,
    voice_a: str,
    voice_b: str,
    speaking_rate: float,
    pitch: float,
):
    _assert_ffmpeg_available()
    pause = AudioSegment.silent(duration=250)
    combined = AudioSegment.silent(duration=0)

    for turn in script:
        speaker = turn["speaker"].upper()
        text = turn["text"]
        voice = voice_a if speaker == "A" else voice_b
        audio_bytes = synthesize_to_mp3_bytes(
            text=text,
            language_code=language_code,
            voice_name=voice,
            speaker=speaker,
            speaking_rate=speaking_rate,
            pitch=pitch,
        )
        seg = AudioSegment.from_file(io.BytesIO(audio_bytes), format="mp3")
        combined += seg + pause

    combined = normalize(combined)
    combined.export(mp3_out_path, format="mp3", bitrate="192k")
