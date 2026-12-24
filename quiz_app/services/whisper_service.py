import os
import whisper

_MODEL = None

def get_whisper_model():
    global _MODEL
    if _MODEL is None:
        _MODEL = whisper.load_model("base")
    return _MODEL

def transcribe_audio(audio_path):
    try:
        model = get_whisper_model()
        result = model.transcribe(audio_path)
        return result["text"]
    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)