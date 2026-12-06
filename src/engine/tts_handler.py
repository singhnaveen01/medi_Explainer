"""Text to speech using gTTS — returns base64 MP3"""

import re, os, base64, tempfile
from gtts import gTTS
from src.engine.languages import LANGUAGES


def text_to_speech_base64(text: str, language: str) -> str:
    lang_cfg = LANGUAGES.get(language, LANGUAGES["English"])
    clean    = re.sub(r"[*_`#\[\]()]", "", text)
    clean    = re.sub(r"\n+", ". ", clean).strip()[:500]
    try:
        tts = gTTS(text=clean, lang=lang_cfg["gtts_lang"], tld=lang_cfg["gtts_tld"], slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            tts.save(f.name)
            audio = open(f.name, "rb").read()
            os.unlink(f.name)
        return base64.b64encode(audio).decode("utf-8")
    except Exception:
        return ""


def audio_player_html(b64: str) -> str:
    return f'<audio autoplay controls style="width:100%;border-radius:8px;height:36px"><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>'
