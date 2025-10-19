import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    gemini_api_key: str
    topic: str
    style: str
    minutes: int
    language_code: str
    voice_a: str
    voice_b: str
    speaking_rate: float
    pitch: float
    episodes_dir: str

def load_settings() -> Settings:
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        topic=os.getenv("DEFAULT_TOPIC", ""),
        style=os.getenv("DEFAULT_STYLE", ""),
        minutes=int(os.getenv("DEFAULT_MINUTES", "5")),
        language_code=os.getenv("TTS_LANGUAGE_CODE", "en-US"),
        voice_a=os.getenv("TTS_VOICE_A", "en-US-Neural2-A"),
        voice_b=os.getenv("TTS_VOICE_B", "en-US-Neural2-D"),
        speaking_rate=float(os.getenv("TTS_SPEAKING_RATE", "1.0")),
        pitch=float(os.getenv("TTS_PITCH", "0.0")),
        episodes_dir=os.getenv("EPISODES_DIR", "episodes"),
    )
