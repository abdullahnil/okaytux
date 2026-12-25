import json
import locale
import os
from pathlib import Path

DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "skytux-voice"
FILE = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "skytux-voice/config.json"

DEFAULTS = {
    "language": "",  # such as tr; empty means the language of the desktop
    "speaker": "tr_TR-dfki-medium",  # a Piper voice in DATA/voices; empty means no spoken replies
    "model": "sonnet",
    "effort": "low",
    "microphone": "",  # the name of a PipeWire source; empty means the default one
    "pause": 1.0,  # seconds of silence that end a sentence
    "idle_minutes": 5,  # listening ends after so long without speech
    "skytux": "",  # the folder of SkyTux, when it is not installed as a package
}


def load(file=FILE):
    try:
        own = json.loads(file.read_text("utf-8"))
    except FileNotFoundError:
        own = {}
    settings = {**DEFAULTS, **{key: value for key, value in own.items() if key in DEFAULTS}}
    if not settings["language"]:
        settings["language"] = (locale.getlocale()[0] or os.environ.get("LANG") or "en")[:2].lower()
    return settings
