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
    def __init__(self, name):
        self._file = DATA / "voices" / f"{name}.onnx" if name else None
        self._voice = None
        self._process = None
        self._stopped = self._hushed = False
        self._lock = threading.Lock()

    @property
    def able(self):
        return self._file is not None and self._file.exists()

    def load(self):
        """Takes a second, so it is done before the first reply where one is going to be read out."""
        if self._voice is None and self.able:
            from piper_tts import PiperVoice
            self._voice = PiperVoice.load(str(self._file))

    def say(self, text):
        """Returns when everything has been heard."""
        text = plain(text)
        self._hushed = False
        self.load()
        if not text or self._voice is None:
            return
        with self._lock:
            if self._stopped or self._hushed:
                return
            self._process = subprocess.Popen(
                ["pw-cat", "--playback", "--raw", "--format", "s16", "--rate", str(self._voice.config.sample_rate),
                 "--channels", "1", "--properties", '{ node.name = "okaytux-mouth" media.role = Communication }', "-"],
                stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            for chunk in self._voice.synthesize(text):
                self._process.stdin.write(chunk.audio_int16_bytes)
            self._process.stdin.close()
        except (OSError, ValueError):
            pass
        self._process.wait()

    def hush(self):
        """Breaks off in the middle of the sentence."""
        with self._lock:
            self._hushed = True
            if self._process is not None:
                self._process.terminate()

    def close(self):
        with self._lock:
            self._stopped = True
            if self._process is not None:
                self._process.terminate()
