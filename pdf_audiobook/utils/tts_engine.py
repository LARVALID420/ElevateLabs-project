"""
tts_engine.py
-------------
Handles text-to-speech conversion using pyttsx3 (offline playback)
and gTTS (for MP3 export). Supports chunked processing to avoid
crashes or freezing on large texts.
"""

import pyttsx3
import threading
import os
import tempfile


# ---------------------------------------------------------------------------
# pyttsx3 – Offline playback
# ---------------------------------------------------------------------------

def build_engine(rate: int = 160, volume: float = 1.0) -> pyttsx3.Engine:
    """
    Initialise and configure a pyttsx3 TTS engine instance.

    Args:
        rate (int): Words per minute for speech rate.
        volume (float): Volume level from 0.0 to 1.0.

    Returns:
        pyttsx3.Engine: Configured engine ready for use.
    """
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume)
    return engine


def play_text_chunks(chunks: list, rate: int = 160, volume: float = 1.0,
                     stop_event: threading.Event = None,
                     on_chunk_done=None) -> None:
    """
    Speak a list of text chunks sequentially using pyttsx3.

    Runs in a background thread to keep the GUI responsive.
    Checks stop_event between each chunk to allow cancellation.

    Args:
        chunks (list[str]): Text chunks to speak.
        rate (int): Speech rate in words per minute.
        volume (float): Volume (0.0 – 1.0).
        stop_event (threading.Event): Set this to stop playback early.
        on_chunk_done (callable): Optional callback after each chunk.
    """
    engine = build_engine(rate=rate, volume=volume)

    for index, chunk in enumerate(chunks):
        if stop_event and stop_event.is_set():
            break
        engine.say(chunk)
        engine.runAndWait()
        if on_chunk_done:
            on_chunk_done(index + 1, len(chunks))

    engine.stop()


# ---------------------------------------------------------------------------
# gTTS – MP3 export
# ---------------------------------------------------------------------------

def save_as_mp3(chunks: list, output_path: str,
                stop_event: threading.Event = None,
                on_chunk_done=None) -> None:
    """
    Convert text chunks to speech and save as a single MP3 file using gTTS.

    Processes each chunk individually (gTTS has a size limit), saves each
    to a temporary file, then concatenates all audio into one MP3.

    Args:
        chunks (list[str]): Text chunks to convert.
        output_path (str): Destination path for the final MP3 file.
        stop_event (threading.Event): Set this to abort early.
        on_chunk_done (callable): Optional progress callback.

    Raises:
        RuntimeError: If gTTS or pydub is unavailable.
    """
    try:
        from gtts import gTTS
        from pydub import AudioSegment
    except ImportError:
        raise RuntimeError(
            "gTTS or pydub is not installed. "
            "Run: pip install gtts pydub"
        )

    temp_files = []

    try:
        for index, chunk in enumerate(chunks):
            if stop_event and stop_event.is_set():
                break

            tts = gTTS(text=chunk, lang="en", slow=False)
            tmp = tempfile.NamedTemporaryFile(
                delete=False, suffix=".mp3"
            )
            tts.save(tmp.name)
            tmp.close()
            temp_files.append(tmp.name)

            if on_chunk_done:
                on_chunk_done(index + 1, len(chunks))

        # Concatenate all temp MP3 files into one
        if temp_files:
            combined = AudioSegment.empty()
            for f in temp_files:
                combined += AudioSegment.from_mp3(f)
            combined.export(output_path, format="mp3")

    finally:
        # Clean up temporary files
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)


def save_as_mp3_simple(chunks: list, output_path: str,
                       stop_event: threading.Event = None,
                       on_chunk_done=None) -> None:
    """
    Fallback MP3 export using gTTS only (no pydub).
    Saves only the first chunk if pydub is not available.
    For full multi-chunk export, pydub must be installed.

    Args:
        chunks (list[str]): Text chunks.
        output_path (str): Output MP3 path.
        stop_event (threading.Event): Cancellation flag.
        on_chunk_done (callable): Progress callback.
    """
    from gtts import gTTS

    # Join all chunks into one string and send to gTTS directly
    # gTTS can handle larger texts natively; we chunk only for pyttsx3
    full_text = " ".join(chunks)

    # gTTS has practical limits; truncate at 5000 chars for safety
    if len(full_text) > 5000:
        full_text = full_text[:5000]

    tts = gTTS(text=full_text, lang="en", slow=False)
    tts.save(output_path)

    if on_chunk_done:
        on_chunk_done(len(chunks), len(chunks))
