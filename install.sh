#!/bin/sh
# Installs for the current user and opens the setup assistant, which does the rest.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
share=${XDG_DATA_HOME:-$HOME/.local/share}
app=$share/skytux-voice/app
name=io.github.abdullahnil.SkyTuxVoice
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")' 2>/dev/null || {
    echo "GTK 4 and libadwaita for Python are missing."
    echo "Fedora: sudo dnf install python3-gobject gtk4 libadwaita"
    echo "Ubuntu: sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 python3-venv"
    exit 1
} >&2

mkdir -p "$app/skytux_voice" "$HOME/.local/bin" "$share/applications" \
    "$share/icons/hicolor/scalable/apps" "$share/icons/hicolor/symbolic/apps" \
    "$share/gnome-shell/extensions/skytux-voice@abdullahnil.github.io"
cp "$here/skytux-voice" "$here/requirements.txt" "$here/LICENSE" "$app/"
cp "$here"/skytux_voice/*.py "$app/skytux_voice/"
cp "$here"/extension/* "$share/gnome-shell/extensions/skytux-voice@abdullahnil.github.io/"
cp "$here/data/$name.svg" "$share/icons/hicolor/scalable/apps/"
cp "$here/data/$name-symbolic.svg" "$share/icons/hicolor/symbolic/apps/"
sed "s|@PROGRAM@|$app/skytux-voice|" "$here/data/$name.desktop" > "$share/applications/$name.desktop"
ln -sf "$app/skytux-voice" "$HOME/.local/bin/skytux-voice"
command -v gtk4-update-icon-cache >/dev/null && gtk4-update-icon-cache -qtf "$share/icons/hicolor" || true
command -v update-desktop-database >/dev/null && update-desktop-database -q "$share/applications" || true

echo "Installed. SkyTux Voice is in the application menu."
[ "${1-}" = --quiet ] || "$app/skytux-voice" >/dev/null 2>&1 &
