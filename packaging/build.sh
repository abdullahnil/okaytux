#!/bin/sh
# Builds dist/okaytux.rpm and dist/okaytux.deb. Needs rpmbuild and dpkg-deb (Fedora: rpm-build, dpkg).
# The names have no version, so that the address of the newest one never changes.
set -eu
cd "$(dirname "$0")/.."
version=$(sed -n 's/^VERSION = "\(.*\)"$/\1/p' okaytux/__init__.py)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p dist
sh packaging/tree.sh "$work/tree"

rpmbuild -bb packaging/okaytux.spec --quiet --define "_topdir $work/rpm" --define "version_ $version" \
    --define "tree $work/tree" --define "dist %{nil}" --define "_rpmdir $PWD/dist" --define "_build_name_fmt okaytux.rpm"

mv "$work/tree/usr/share/licenses/okaytux/LICENSE" "$work/tree/usr/share/doc/okaytux/copyright"
rm -r "$work/tree/usr/share/licenses"
mkdir "$work/tree/DEBIAN"
sed "s/@VERSION@/$version/" packaging/control > "$work/tree/DEBIAN/control"
echo "Installed-Size: $(du -sk "$work/tree/usr" | cut -f1)" >> "$work/tree/DEBIAN/control"
dpkg-deb --root-owner-group -Zxz --build "$work/tree" dist/okaytux.deb
ls -l dist
