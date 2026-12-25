#!/bin/sh
# Installs for the current user and opens the setup assistant, which does the rest.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
share=${XDG_DATA_HOME:-$HOME/.local/share}
app=$share/okaytux/app
name=io.github.abdullahnil.OkayTux
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")' 2>/dev/null || {
    echo "GTK 4 and libadwaita for Python are missing."
    echo "Fedora: sudo dnf install gtk4 libadwaita python3-gobject python3-pillow gtk3 gstreamer1-plugins-base pipewire-gstreamer"
    echo "Ubuntu: sudo apt install gir1.2-gtk-4.0 gir1.2-adw-1 python3-venv python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-gst-plugins-base-1.0 gstreamer1.0-plugins-base gstreamer1.0-pipewire"
    echo "Arch:   sudo pacman -S --needed gtk4 libadwaita python-gobject python-pillow gtk3 gst-plugins-base-libs gst-plugin-pipewire"
    exit 1
} >&2

mkdir -p "$app/okaytux" "$app/bin" "$HOME/.local/bin" "$share/applications" \
    "$share/icons/hicolor/scalable/apps" "$share/icons/hicolor/symbolic/apps" \
    "$share/gnome-shell/extensions/okaytux@abdullahnil.github.io"
cp "$here/requirements.txt" "$here/LICENSE" "$app/"
cp "$here/bin/okaytux" "$app/bin/"
cp "$here"/okaytux/*.py "$app/okaytux/"
cp -R "$here/vendor" "$app/"
cp "$here"/extension/* "$share/gnome-shell/extensions/okaytux@abdullahnil.github.io/"
cp "$here/data/$name.svg" "$share/icons/hicolor/scalable/apps/"
cp "$here/data/$name-symbolic.svg" "$share/icons/hicolor/symbolic/apps/"
# Put in place in one step, and only if it changed: menu extensions such as ArcMenu read this file inside GNOME Shell, and
# a half-written one crashes the library they use, and the whole desktop with it.
entry=$share/applications/$name.desktop
sed "s|@PROGRAM@|$app/bin/okaytux|" "$here/data/$name.desktop" > "$entry.new"
if [ -f "$entry" ] && [ "$(cat "$entry.new")" = "$(cat "$entry")" ]; then rm "$entry.new"; else mv "$entry.new" "$entry"; fi
ln -sf "$app/bin/okaytux" "$HOME/.local/bin/okaytux"
command -v gtk4-update-icon-cache >/dev/null && gtk4-update-icon-cache -qtf "$share/icons/hicolor" || true
command -v update-desktop-database >/dev/null && update-desktop-database -q "$share/applications" || true

echo "Installed. OkayTux is in the application menu."
[ "${1-}" = --quiet ] || "$app/bin/okaytux" >/dev/null 2>&1 &
