Name:           okaytux
Version:        %{version_}
Release:        1%{?dist}
Summary:        Talk with Claude Code about your GNOME desktop
License:        GPL-3.0-or-later
URL:            https://okaytux.abdullahnil.com
BuildArch:      noarch

Requires:       python3 >= 3.11
Requires:       gnome-shell >= 50
Requires:       gtk4
Requires:       libadwaita >= 1.8
Requires:       python3-gobject
Requires:       pipewire-utils
# For the included SkyTux
Requires:       gtk3
Requires:       python3-pillow
Requires:       gstreamer1-plugins-base
Requires:       pipewire-gstreamer

%description
A penguin in the GNOME panel or a keyboard shortcut switches it on; from then on
you just speak. Claude Code works in your windows, through the included SkyTux by
Yusuf Yonturk, and the answer is read out. Claude Code is not included.

%install
cp -a %{tree}/. %{buildroot}/

%files
%license /usr/share/licenses/okaytux/LICENSE
%doc /usr/share/doc/okaytux/README.md
/usr/bin/okaytux
/usr/share/okaytux/
/usr/share/applications/io.github.abdullahnil.OkayTux.desktop
/usr/share/icons/hicolor/scalable/apps/io.github.abdullahnil.OkayTux.svg
/usr/share/icons/hicolor/symbolic/apps/io.github.abdullahnil.OkayTux-symbolic.svg
/usr/share/gnome-shell/extensions/okaytux@abdullahnil.github.io/
