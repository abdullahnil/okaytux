#!/usr/bin/env python3
"""Builds the OkayTux website into _site/. Open _site/index.html to look at it; no server is needed.

    python3 site/build.py

The version, the penguin's drawing, the list of voices, the logo and the screenshots come from the app, so that the page
always shows what the app does. Only the standard library is needed.
"""

import json
import re
import shutil
import sys
from pathlib import Path

# Whether https://github.com/abdullahnil/okaytux is open. If not, the page says so and hides the links to it.
PUBLISHED = True

ROOT = Path(__file__).resolve().parent.parent
SITE, OUT = ROOT / "site", ROOT / "_site"
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from okaytux.voices import LANGUAGES, VOICES  # noqa: E402

version = re.search(r'^VERSION = "([^"]+)"', (ROOT / "okaytux/__init__.py").read_text(encoding="utf-8"), re.M).group(1)
voices = VOICES
languages = [{"code": code, "name": name, "voice": code in voices,
              "mb": round(voices[code].size / 1e6) if code in voices else 0,
              "licence": voices[code].licence if code in voices else ""} for code, name in LANGUAGES.items()]
fill = {"{{VERSION}}": version, "{{PUBLISHED}}": "yes" if PUBLISHED else "no",
        "{{LANGUAGES}}": json.dumps(languages, ensure_ascii=False)}

OUT.mkdir(exist_ok=True)
for name in ("index.html", "site.js", "style.css"):
    text = (SITE / name).read_text(encoding="utf-8")
    for mark, value in fill.items():
        text = text.replace(mark, value)
    (OUT / name).write_text(text, encoding="utf-8")
# The panel's own drawing. Without "export" it is a plain script, which also works from a folder.
penguin = (ROOT / "extension/penguin.js").read_text(encoding="utf-8")
(OUT / "penguin.js").write_text(re.sub(r"^export ", "", penguin, flags=re.M), encoding="utf-8")
for folder in ("fonts", "ses"):
    shutil.copytree(SITE / folder, OUT / folder, dirs_exist_ok=True)
shutil.copy(ROOT / "data/io.github.abdullahnil.OkayTux.svg", OUT / "logo.svg")
for name in ("setup", "permissions", "window"):
    for end in (".png", ".tr.png"):
        shutil.copy(ROOT / "docs" / (name + end), OUT / (name + end))
(OUT / ".nojekyll").write_text("")
print(f"Built {OUT} for OkayTux {version}" + ("" if PUBLISHED else ", marked as not published yet"))
