#!/bin/sh
# Removes everything install.sh and the setup assistant put on this computer, except the settings.
set -eu
share=${XDG_DATA_HOME:-$HOME/.local/share}
name=io.github.abdullahnil.SkyTuxVoice
gnome-extensions disable skytux-voice@abdullahnil.github.io 2>/dev/null || true
rm -rf "$share/skytux-voice" "$share/gnome-shell/extensions/skytux-voice@abdullahnil.github.io"
rm -f "$HOME/.local/bin/skytux-voice" "$share/applications/$name.desktop" \
    "$share/icons/hicolor/scalable/apps/$name.svg" "$share/icons/hicolor/symbolic/apps/$name-symbolic.svg"
echo "The SkyTux extension stays, because SkyTux itself may use it: gnome-extensions uninstall skytux@yusuf-yonturk.github.io"
echo "Removed. The settings are still in ${XDG_CONFIG_HOME:-$HOME/.config}/skytux-voice."
