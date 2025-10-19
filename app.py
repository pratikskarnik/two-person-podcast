import os
import time
import json
import streamlit as st
from datetime import datetime
from src.config import load_settings
from src.llm import generate_dialogue_script
from src.audio import build_episode_mp3
from src.storage import save_episode_metadata, list_episodes

st.set_page_config(page_title="Podcast Generator", page_icon="🎙️", layout="centered")

settings = load_settings()

st.title("🎙️ Two-Person Podcast Generator")
st.caption("Gemini for script • Google Cloud TTS for audio")

with st.sidebar:
    st.header("Settings")
    settings.topic = st.text_input("Topic", value=settings.topic or "The future of renewable energy")
    settings.style = st.text_input("Style/tones", value=settings.style or "Insightful, friendly, lightly humorous")
    settings.minutes = st.slider("Target length (minutes)", 1, 20, settings.minutes or 5)
    st.subheader("Voices")
    settings.language_code = st.text_input("Language code", value=settings.language_code)
    settings.voice_a = st.text_input("Voice A", value=settings.voice_a)
    settings.voice_b = st.text_input("Voice B", value=settings.voice_b)
    settings.speaking_rate = st.number_input("Speaking rate", min_value=0.25, max_value=4.0, value=float(settings.speaking_rate), step=0.05)
    settings.pitch = st.number_input("Pitch", min_value=-20.0, max_value=20.0, value=float(settings.pitch), step=0.5)

col1, col2 = st.columns(2)
with col1:
    run_btn = st.button("Generate Episode", type="primary")
with col2:
    refresh_btn = st.button("Refresh History")

if run_btn:
    with st.status("Generating script...", expanded=False) as status:
        try:
            script = generate_dialogue_script(
                api_key=settings.gemini_api_key,
                topic=settings.topic,
                minutes=settings.minutes,
                style=settings.style,
                language_code=settings.language_code,
            )
            print(script)
            status.update(label="Synthesizing voices...", state="running")
            output_dir = settings.episodes_dir
            os.makedirs(output_dir, exist_ok=True)
            filename_base = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{settings.topic.strip().replace(' ', '_')[:50]}"
            mp3_path = os.path.join(output_dir, f"{filename_base}.mp3")

            build_episode_mp3(
                script=script,
                mp3_out_path=mp3_path,
                language_code=settings.language_code,
                voice_a=settings.voice_a,
                voice_b=settings.voice_b,
                speaking_rate=settings.speaking_rate,
                pitch=settings.pitch,
            )
            print("Episode created")
            status.update(label="Saving metadata...", state="running")
            meta = {
                "topic": settings.topic,
                "style": settings.style,
                "minutes": settings.minutes,
                "language_code": settings.language_code,
                "voice_a": settings.voice_a,
                "voice_b": settings.voice_b,
                "created_at": datetime.now().isoformat(),
                "file": os.path.basename(mp3_path),
            }
            save_episode_metadata(settings.episodes_dir, meta)
            status.update(label="Done!", state="complete")
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

if run_btn:
    st.success("Episode generated!")

# History
st.subheader("Episodes")
episodes = list_episodes(settings.episodes_dir)
if refresh_btn:
    episodes = list_episodes(settings.episodes_dir)

if not episodes:
    st.info("No episodes yet. Generate one!")
else:
    for ep in episodes:
        with st.expander(f"{ep.get('created_at','')} - {ep.get('topic','')}"):
            mp3_path = os.path.join(settings.episodes_dir, ep.get('file',''))
            if os.path.exists(mp3_path):
                st.audio(mp3_path)
                with open(mp3_path, "rb") as f:
                    st.download_button("Download MP3", f, file_name=os.path.basename(mp3_path))
            st.json(ep)
