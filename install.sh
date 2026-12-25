#!/bin/sh
# Installs for the current user. Usage: ./install.sh [FOLDER OF SKYTUX]
set -eu
here=$(cd "$(dirname "$0")" && pwd)
data=${XDG_DATA_HOME:-$HOME/.local/share}/skytux-voice
config=${XDG_CONFIG_HOME:-$HOME/.config}/skytux-voice/config.json
extension=${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions/skytux-voice@abdullahnil.github.io
for tool in python3 curl sha256sum pw-cat pw-record systemd-run gnome-extensions; do
    command -v "$tool" >/dev/null || { echo "$tool is missing." >&2; exit 1; }
done

mkdir -p "$data/voices" "$HOME/.local/bin" "$extension"
[ -x "$data/venv/bin/python" ] || python3 -m venv "$data/venv"
if command -v uv >/dev/null; then
    uv pip install -q --python "$data/venv/bin/python" --reinstall-package skytux-voice "$here"
else
    "$data/venv/bin/python" -m pip install -q --upgrade "$here"
fi
ln -sf "$data/venv/bin/skytux-voice" "$HOME/.local/bin/skytux-voice"

# fetch FILE SHA256 ADDRESS
fetch() {
    echo "$2  $1" | sha256sum -c --status 2>/dev/null && return
    curl -fL --progress-bar -o "$1.part" "$3"
    echo "$2  $1.part" | sha256sum -c --status || { echo "$1 is not the expected file." >&2; exit 1; }
    mv "$1.part" "$1"
}
fetch "$data/silero_vad.onnx" 597d30b3ec076608d059477bb14cfeffdf951bf5cae370d38f65d33bbfe82004 \
    https://github.com/snakers4/silero-vad/raw/v6.0/src/silero_vad/data/silero_vad.onnx
voices=https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium/tr_TR-dfki-medium.onnx
fetch "$data/voices/tr_TR-dfki-medium.onnx" 2a1eeca0c95bbd0b941544c78f2e70403c12498f6f19a6b61c3f95aa2fed8e25 "$voices"
fetch "$data/voices/tr_TR-dfki-medium.onnx.json" 78a1d043af1f005527a76cccdde27bd628264db66069f179631288cfc7c92094 "$voices.json"

if [ $# -gt 0 ] && [ ! -e "$config" ]; then
    mkdir -p "$(dirname "$config")"
    python3 -c 'import json, os, sys; print(json.dumps({"skytux": os.path.abspath(sys.argv[1])}, indent=2))' "$1" > "$config"
fi
cp "$here"/extension/* "$extension/"
echo "Installed. Next:
1. Run: skytux-voice setup      Answer Yes, then leave with /exit.
2. Log out and in again.
3. Run: gnome-extensions enable skytux-voice@abdullahnil.github.io"
