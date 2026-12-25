import os
import re
import uuid
from django.conf import settings
import yt_dlp

YOUTUBE_REGEX = re.compile(
    r'(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
)

def normalize_youtube_url(url):
    """Validates a YouTube URL and normalizes it to the standard watch format."""
    match = YOUTUBE_REGEX.search(url or "")
    if not match:
        raise ValueError("Invalid Youtube URL.")
    video_id = match.group(1)
    return f"https://www.youtube.com/watch?v={video_id}"


def download_audio(viedo_url):
    """Downloads audio from the given video URL as an MP3 file into MEDIA_ROOT."""
    os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
    out_path = os.path.join(settings.MEDIA_ROOT, f"{uuid.uuid4()}.mp3")
    ydl_opts = {
        "format": "ba/b",
        "outtmpl": out_path.replace(".mp3", ".%(ext)s"),
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}],
        # "extractor_args": {"youtube": {"player_client": ["android", "web"]}},
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([viedo_url])
    return out_path