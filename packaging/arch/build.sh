#!/bin/sh
# Builds dist/okaytux.pkg.tar.zst on Arch, as root in a container. Needs base-devel and git.
set -eu
cd "$(dirname "$0")/../.."
version=$(sed -n 's/^VERSION = "\(.*\)"$/\1/p' okaytux/__init__.py)
work=$(mktemp -d)
git -c safe.directory="$PWD" archive --prefix=okaytux/ -o "$work/okaytux.tar.gz" HEAD
sum=$(sha256sum "$work/okaytux.tar.gz" | cut -d' ' -f1)
sed -e "s/@VERSION@/$version/" -e "s/@SUM@/$sum/" packaging/arch/PKGBUILD > "$work/PKGBUILD"
id builder >/dev/null 2>&1 || useradd -m builder
chown -R builder "$work"
su builder -c "cd '$work' && makepkg -d --noconfirm"
mkdir -p dist
cp "$work/okaytux-$version-1-any.pkg.tar.zst" dist/okaytux.pkg.tar.zst
rm -r "$work"
ls -l dist
