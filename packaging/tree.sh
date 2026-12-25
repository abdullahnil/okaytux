#!/bin/sh
# Installs OkayTux into a file tree, the same way for every package format: packaging/tree.sh ROOT
set -eu
root=$1
cd "$(dirname "$0")/.."
share=$root/usr/share
app=$share/okaytux
name=io.github.abdullahnil.OkayTux
install -d "$root/usr/bin" "$app/okaytux" "$app/bin" "$share/applications" "$share/doc/okaytux" "$share/licenses/okaytux" \
    "$share/icons/hicolor/scalable/apps" "$share/icons/hicolor/symbolic/apps" \
    "$share/gnome-shell/extensions/okaytux@abdullahnil.github.io"
install -m 755 bin/okaytux "$app/bin/"
install -m 644 requirements.txt "$app/"
install -m 644 okaytux/*.py "$app/okaytux/"
cp -R vendor "$app/"
find "$app/vendor" -name __pycache__ -prune -exec rm -rf {} +
find "$app/vendor" -type d -exec chmod 755 {} +
find "$app/vendor" -type f -exec chmod 644 {} +
ln -s ../share/okaytux/bin/okaytux "$root/usr/bin/okaytux"
install -m 644 extension/* "$share/gnome-shell/extensions/okaytux@abdullahnil.github.io/"
install -m 644 "data/$name.svg" "$share/icons/hicolor/scalable/apps/"
install -m 644 "data/$name-symbolic.svg" "$share/icons/hicolor/symbolic/apps/"
sed "s|@PROGRAM@|/usr/bin/okaytux|" "data/$name.desktop" > "$share/applications/$name.desktop"
chmod 644 "$share/applications/$name.desktop"
install -m 644 README.md "$share/doc/okaytux/"
install -m 644 LICENSE "$share/licenses/okaytux/"
