"""Reads replies out with Piper, on this computer."""
import re
import subprocess
import threading

from .config import DATA


def plain(text):
    """Text as it is said: no Markdown, no code, no addresses."""
    text = re.sub(r"```.*?(```|\Z)", " ", text, flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"^\s*(#+|[-*+>]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"[*_`|~]+", "", text)
    text = re.sub("[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f]", "", text)
    return re.sub(r"\s+", " ", text).strip()


class Mouth:
    def __init__(self, speaker):
        self._voice = None
        self._process = None
        self._stopped = False
        self._lock = threading.Lock()
        if speaker:
            from piper_tts import PiperVoice
            self._voice = PiperVoice.load(str(DATA / "voices" / f"{speaker}.onnx"))

    def say(self, text):
        """Returns when everything has been heard."""
        text = plain(text)
        if not text or self._voice is None:
            return
        with self._lock:
            if self._stopped:
                return
            self._process = subprocess.Popen(
                ["pw-cat", "--playback", "--raw", "--format", "s16", "--rate", str(self._voice.config.sample_rate),
                 "--channels", "1", "--properties", '{ node.name = "skytux-voice-mouth" media.role = Communication }', "-"],
                stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            for chunk in self._voice.synthesize(text):
                self._process.stdin.write(chunk.audio_int16_bytes)
            self._process.stdin.close()
        except (OSError, ValueError):
            pass
        self._process.wait()

    def close(self):
        with self._lock:
            self._stopped = True
            if self._process is not None:
                self._process.terminate()
