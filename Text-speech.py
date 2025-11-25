import asyncio
import streamlit as st
from gtts import gTTS
from googletrans import Translator  # keep if you want to try googletrans
# fallback translator library (install if needed): pip install deep-translator

# --- App Title and Description ---
st.title("Text to Speech App")
st.write("This App allows you to convert text to speech")

st.subheader("Enter Text Below:")

# --- Sidebar ---
st.sidebar.header("Playback Options")

# Slider: min, max, default, step
speed = st.sidebar.slider("Playback speed", 0.25, 2.0, 1.0, step=0.25)

language_option = st.sidebar.selectbox("Select language", ["English", "Telugu", "Hindi"])
if language_option == "English":
    language_code = "en"
elif language_option == "Telugu":
    language_code = "te"
elif language_option == "Hindi":
    language_code = "hi"
else:
    language_code = "en"

# --- Main Page Content ---
text = st.text_input(
    "Enter the text you want to convert to speech",
    "Hello, welcome to the Text to Speech App!"
)

translator = Translator()

def safe_translate(tr, text_to_translate, dest_lang):
    """
    Try to get a synchronous translation result.
    Handles:
      - normal Translator returning object with .text
      - translator returning coroutine (tries asyncio.run)
      - fallback to deep-translator if other methods fail
    """
    try:
        translated = tr.translate(text_to_translate, dest=dest_lang)
        # If translator returned a coroutine, handle that
        if asyncio.iscoroutine(translated):
            # Try to run coroutine (may fail if an event loop is already running)
            try:
                translated = asyncio.run(translated)
            except RuntimeError:
                # Running inside an event loop -> can't use asyncio.run
                # We'll raise to go to fallback below
                raise
        # Try to get .text attribute (googletrans style)
        if hasattr(translated, "text"):
            return translated.text
        # if the translator returned a plain string
        return str(translated)
    except Exception:
        # Fallback to deep-translator if available
        try:
            from deep_translator import GoogleTranslator
            return GoogleTranslator(source='auto', target=dest_lang).translate(text_to_translate)
        except Exception as e:
            # Last resort: return original text and print a message
            st.warning("Automatic translation failed; using original text.")
            return text_to_translate

if st.button("Play"):
    translated_text = safe_translate(translator, text, language_code)

    # gTTS expects a string
    if not isinstance(translated_text, str):
        translated_text = str(translated_text)

    # Create TTS and save as mp3 (gTTS produces mp3)
    text_to_speech = gTTS(text=translated_text, lang=language_code)
    out_file = "gtts.mp3"
    text_to_speech.save(out_file)

    # Optional: you asked for playback speed in the sidebar.
    # gTTS doesn't support arbitrary speed directly. If you want to change
    # playback speed you would need to post-process audio with pydub/ffmpeg.
    # For now we'll ignore 'speed' except to show it on the UI.
    st.write(f"Requested playback speed: {speed}×")

    # Serve the mp3
    with open(out_file, "rb") as f:
        sound_bytes = f.read()
    st.audio(sound_bytes, format="audio/mp3", start_time=0)
