import json
from typing import List, Dict
import google.generativeai as genai

SYSTEM_PROMPT = (
    "You are a podcast writer. Given a topic, produce a two-person dialogue between Speaker A and Speaker B. "
    "Write engaging, concise turns. Avoid monologues longer than 3 sentences. Target total duration approximately as requested. Keep the conversation close to or slightly above the requested duration."
    "Reverify the duration of the conversation after writing it."
    "Return ONLY valid JSON with the schema: {\n 'turns': [ {'speaker': 'A'|'B', 'text': '...'} ]\n}."
)

def generate_dialogue_script(api_key: str, topic: str, minutes: int, style: str, language_code: str = "en-US") -> List[Dict]:
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY")
    genai.configure(api_key=api_key)

    lang_hint = "Write all dialogue text in the specified language."
    if (language_code or "").lower().startswith("hi"):
        lang_hint = "Write all dialogue text in Hindi using Devanagari script. In case of hindi both speakers are male."

    prompt = (
        f"Topic: {topic}\n"
        f"Target minutes: {minutes}\n"
        f"Style: {style}\n"
        f"Language: {language_code}\n"
        f"{lang_hint}\n"
        f"Output strictly JSON as described."
    )

    model = genai.GenerativeModel("gemini-2.5-flash")
    resp = model.generate_content([SYSTEM_PROMPT, prompt])
    text = resp.text

    # Try to extract JSON
    try:
        data = json.loads(text)
    except Exception:
        # Fallback: try to find JSON block
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            data = json.loads(text[start:end+1])
        else:
            raise ValueError("Model did not return valid JSON")

    turns = data.get("turns", [])
    # Basic validation and cleanup
    clean_turns = []
    for t in turns:
        sp = t.get("speaker", "").strip().upper()
        if sp not in ("A", "B"):
            continue
        tx = t.get("text", "").strip()
        if not tx:
            continue
        clean_turns.append({"speaker": sp, "text": tx})

    if not clean_turns:
        raise ValueError("Empty script generated")
    return clean_turns
