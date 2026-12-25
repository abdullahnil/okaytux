#!/bin/sh
# Removes everything install.sh and the setup assistant put on this computer, except the settings.
set -eu
share=${XDG_DATA_HOME:-$HOME/.local/share}
name=io.github.abdullahnil.OkayTux
gnome-extensions disable okaytux@abdullahnil.github.io 2>/dev/null || true
rm -rf "$share/okaytux" "$share/gnome-shell/extensions/okaytux@abdullahnil.github.io"
rm -f "$HOME/.local/bin/okaytux" "$share/applications/$name.desktop" \
    "$share/icons/hicolor/scalable/apps/$name.svg" "$share/icons/hicolor/symbolic/apps/$name-symbolic.svg"
# Otherwise the cache still names the removed icons, and hides those of the package.
command -v gtk4-update-icon-cache >/dev/null && gtk4-update-icon-cache -qtf "$share/icons/hicolor" || true
echo "The SkyTux extension stays, because SkyTux itself may use it: gnome-extensions uninstall skytux@yusuf-yonturk.github.io"
echo "Removed. The settings are still in ${XDG_CONFIG_HOME:-$HOME/.config}/okaytux."
