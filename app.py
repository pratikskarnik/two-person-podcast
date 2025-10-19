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
can_run = True

st.title("🎙️ Two-Person Podcast Generator")
st.caption("Gemini for script • Google Cloud TTS for audio")

with st.sidebar:
    st.header("Settings")
    settings.topic = st.text_input("Topic", value=settings.topic or "The future of renewable energy")
    settings.style = st.text_input("Style/tones", value=settings.style or "Insightful, friendly, lightly humorous")
    settings.minutes = st.slider("Target length (minutes)", 1, 20, settings.minutes or 5)
    st.subheader("Voices")
    # Language toggle
    use_english = st.toggle("Language: English (toggle for Hindi)", value=(settings.language_code or "").lower().startswith("en"))
    settings.language_code = "en-US" if use_english else "hi-IN"
    st.markdown(f"**Selected language:** {'English (en-US)' if use_english else 'Hindi (hi-IN)'}")

    # Resolve env-configured Piper voice paths for each language
    en_a = (os.getenv("PIPER_VOICE_EN_A", "").strip().strip("'\""))
    en_b = (os.getenv("PIPER_VOICE_EN_B", "").strip().strip("'\""))
    hi_a = (os.getenv("PIPER_VOICE_HI_A", "").strip().strip("'\""))
    hi_b = (os.getenv("PIPER_VOICE_HI_B", "").strip().strip("'\""))

    # Speaker A toggle between A/B for selected language
    st.caption("Speaker A voice")
    a_use_b = st.toggle("Use Voice B for Speaker A (otherwise Voice A)", value=False)
    if use_english:
        settings.voice_a = en_b if a_use_b and en_b else en_a
        if not (en_a or en_b):
            st.warning("No English Piper voices set in env (PIPER_VOICE_EN_A/B)")
            can_run = False
    else:
        settings.voice_a = hi_b if a_use_b and hi_b else hi_a
        if not (hi_a or hi_b):
            st.warning("No Hindi Piper voices set in env (PIPER_VOICE_HI_A/B)")
            can_run = False

    # Speaker B toggle between A/B for selected language
    st.caption("Speaker B voice")
    b_use_b = st.toggle("Use Voice B for Speaker B (otherwise Voice A)", value=True)
    if use_english:
        settings.voice_b = en_b if b_use_b and en_b else en_a
    else:
        settings.voice_b = hi_b if b_use_b and hi_b else hi_a

    # Show resolved voice paths and enforce distinct voices
    st.markdown("**Resolved voices**")
    st.code(f"A: {settings.voice_a or '(none)'}\nB: {settings.voice_b or '(none)'}", language="text")
    if (settings.voice_a and settings.voice_b) and (settings.voice_a.strip().strip("'\"") == settings.voice_b.strip().strip("'\"")):
        st.error("Voice A and Voice B must be different. Adjust the toggles or set different env paths.")
        can_run = False
    if not settings.voice_a or not settings.voice_b:
        st.error("Both Voice A and Voice B must be set for the selected language.")
        can_run = False

    settings.speaking_rate = st.number_input("Speaking rate", min_value=0.25, max_value=4.0, value=float(settings.speaking_rate), step=0.05)
    settings.pitch = st.number_input("Pitch", min_value=-20.0, max_value=20.0, value=float(settings.pitch), step=0.5)

col1, col2 = st.columns(2)
with col1:
    run_btn = st.button("Generate Episode", type="primary", disabled=not can_run)
with col2:
    refresh_btn = st.button("Refresh History")

if run_btn:
    # Server-side guards to enforce constraints
    if not can_run:
        st.stop()
    if (settings.voice_a and settings.voice_b) and (settings.voice_a.strip().strip("'\"") == settings.voice_b.strip().strip("'\"")):
        st.error("Voice A and Voice B cannot be the same.")
        st.stop()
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
