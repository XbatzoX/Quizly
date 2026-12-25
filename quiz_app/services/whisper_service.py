import os
import whisper

_MODEL = None

def get_whisper_model():
    """Loads and caches the Whisper speech-to-text model."""
    global _MODEL
    if _MODEL is None:
        _MODEL = whisper.load_model("tiny")
    return _MODEL

def transcribe_audio(audio_path):
    """Transcribes the given audio file to text and deletes the file afterward."""
    try:
        model = get_whisper_model()
        result = model.transcribe(audio_path)
        return result["text"]
    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)