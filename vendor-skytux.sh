#!/bin/sh
# Takes SkyTux into vendor/skytux from a git checkout of it: ./vendor-skytux.sh FOLDER [REVISION]
set -eu
from=$1 revision=${2:-HEAD}
to=$(cd "$(dirname "$0")" && pwd)/vendor/skytux
fresh=$(mktemp -d)
git -C "$from" archive "$revision" skytux gnome-extension LICENSE | tar -x -C "$fresh"
mkdir -p "$to"
for part in skytux gnome-extension; do rsync -a --delete "$fresh/$part/" "$to/$part/"; done
cp "$fresh/LICENSE" "$to/LICENSE"
git -C "$from" diff "$(git -C "$from" merge-base origin/main "$revision")" "$revision" -- skytux gnome-extension > "$to/changes.patch"
echo "Taken from $(git -C "$from" rev-parse "$revision"), based on $(git -C "$from" merge-base origin/main "$revision") of SkyTux."
echo "Now update vendor/skytux/README.md."
