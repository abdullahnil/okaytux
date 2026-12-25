import json
import locale
import os
from pathlib import Path

from .voices import LANGUAGES

DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "okaytux"
FILE = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "okaytux/config.json"
INCLUDED = Path(__file__).resolve().parent.parent / "vendor/skytux"

DEFAULTS = {
    "language": "",  # such as tr; empty means the language of the desktop
    "speak": True,  # read the replies out; otherwise they appear as text on the screen
    "captions": True,  # show what was said, what Claude does and its reply as text also when they are read out
    "model": "sonnet",
    "effort": "low",
    "microphone": "",  # the name of a PipeWire source; empty means the default one
    "pause": 1.0,  # seconds of silence that end a sentence
    "shortcut": "<Control><Alt>o",  # switches the listening on and off; empty means none
    "position": "right",  # of the penguin in the panel: far-left, left, right or far-right
    "idle_minutes": 5,  # listening ends after so long without speech
    "updates": True,  # ask GitHub once a day whether there is a newer version
    "skytux": "",  # the folder of another SkyTux, to use instead of the included one
}


def desktop_language():
    return (locale.getlocale()[0] or os.environ.get("LANG") or "en")[:2].lower()


def load(file=FILE):
    try:
        own = json.loads(file.read_text("utf-8"))
    except FileNotFoundError:
        own = {}
    settings = {**DEFAULTS, **{key: value for key, value in own.items() if key in DEFAULTS}}
    if settings["language"] not in LANGUAGES:
        settings["language"] = desktop_language() if desktop_language() in LANGUAGES else "en"
    return settings


def save(changes, file=FILE):
    settings = {**load(file), **changes}
    file.parent.mkdir(parents=True, exist_ok=True)
    part = file.with_suffix(".part")
    part.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", "utf-8")
    part.replace(file)
    return settings


def skytux(settings):
    """The folder SkyTux is started from."""
    return Path(settings["skytux"]).expanduser() if settings["skytux"] else INCLUDED
