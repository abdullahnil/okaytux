<img src="docs/logo.png" width="128" align="right" alt="">

# OkayTux

**You say it, it does it.** An open-source Skydive alternative for Linux that runs Claude Code. A penguin in the GNOME
panel or a keyboard shortcut switches it on; from then on you just speak. Claude works in your windows and answers aloud.

**[okaytux.abdullahnil.com](https://okaytux.abdullahnil.com)** shows it at work, in English and Turkish.

Say it "OK Tux". You start it with a click on the penguin or with **Ctrl+Alt+O**; it does not wake up when you call it.

<img src="docs/panel.png" width="560" alt="The penguin in the panel: asleep, starting, listening, hearing you, working and speaking">

> **Built on [SkyTux](https://github.com/Yusuf-Yonturk/skytux) by Yusuf Yontürk**, which gives Claude its eyes and hands.
> See [Credits](#credits).

**This is an early version.** It has mostly been tried on test desktops so far. If something does not work, please
[open an issue](https://github.com/abdullahnil/okaytux/issues).

## How it works

1. A small model (Silero VAD) finds speech in the microphone **on your computer**.
2. Only that speech goes to a Claude Code session without a window. Its own `/voice` dictation, on Anthropic's servers,
   turns it into text. No graphics card is needed.
3. Claude acts through SkyTux.
4. Piper reads the answer out, on your computer. The microphone is ignored meanwhile.

Say "dur", "iptal" or "stop" while Claude works to interrupt it. A click on the penguin or the shortcut ends everything.
A conversation is remembered for 30 minutes after that.

## Install

Fedora 44:

    sudo dnf install https://github.com/abdullahnil/okaytux/releases/latest/download/okaytux.rpm

Ubuntu 26.04:

    wget -O okaytux.deb https://github.com/abdullahnil/okaytux/releases/latest/download/okaytux.deb
    sudo apt install ./okaytux.deb

Arch:

    curl -LO https://github.com/abdullahnil/okaytux/releases/latest/download/okaytux.pkg.tar.zst
    sudo pacman -U okaytux.pkg.tar.zst

Then open **OkayTux** from the application menu. The setup assistant checks what is needed, lets you choose the language, voice and microphone, downloads
the speech models, asks for Claude Code's permission and lets you choose what Claude may use. You log out and in once at the end.

<img src="docs/setup.png" width="260" alt="The setup assistant"> <img src="docs/permissions.png" width="260" alt="The page where you choose what Claude may use"> <img src="docs/window.png" width="260" alt="The window with a conversation">

You need GNOME 50 or 51 (Fedora 44, Ubuntu 26.04, Arch), PipeWire, Python 3.11+ and Claude Code signed in with a **claude.ai account**. Dictation does
not work with an API key.

OkayTux asks GitHub once a day whether there is a newer version, and offers it in its window and in the penguin's menu.
It downloads the package, compares its checksum and installs it when you agree and give your password; log out and in once
afterwards. You can switch the check off in the settings. The commands above update it too. `sudo dnf remove okaytux`,
`sudo apt remove okaytux` or `sudo pacman -R okaytux` removes it. The speech models and the settings stay in
`~/.local/share/okaytux` and `~/.config/okaytux` until you delete them.

To install from the source code for your user only, clone this repository and run `./install.sh`; `./uninstall.sh` removes
that. GNOME prefers this copy to the package, so remove it before you change to the package.

On Arch a new Python can arrive before the speech software supports it. If `uv` is installed, the setup assistant uses it
to fetch the Python it needs. After any upgrade of Python it installs the speech software again.

SkyTux and its GNOME extension come with the app. If you already use SkyTux, both share the extension and the list of
applications you allowed. The assistant tells you if another version of the extension is installed.

20 languages can be spoken. Replies are read out in all of them but Japanese; the assistant shows the licence of each
voice. Those for Turkish, Hindi, Indonesian and Korean are not for commercial use.

## Text on the screen and silent mode

What you said, what Claude is doing and its reply appear as text next to the mouse pointer, so you notice at once when you
were misheard. You can switch the text off in the settings, for example while you share your screen.

In silent mode nothing is read out and there is only the text. Switch it on in the penguin's menu (right click) or in the
settings, also in the middle of a conversation.

## Whose mouse is it?

<img src="docs/pointer.png" width="75" align="right" alt="An orange and black arrow with the penguin">

While Claude moves the mouse, the pointer is orange and black and has the penguin next to it. As soon as you move your own
mouse, you get your pointer back, and Claude stops.

## Settings

They are in the window, the keyboard shortcut and the penguin's place in the top bar too. The file is `~/.config/okaytux/config.json`. Two can only be changed there: `effort` (`low`),
and `skytux`, the folder of another SkyTux to use instead of the included one.

## Safety

- The session has SkyTux's four tools and nothing else: no shell, files, browser extension, plugins or connectors.
- SkyTux asks in its own window before an application is used that you have not allowed. Only a click answers it, never a
  voice.
- In the setup assistant and the settings you can allow applications beforehand, and take it back. One switch covers the
  ordinary ones. Terminals, file managers, code editors and system tools have to be allowed one by one, after a warning,
  and are best left off. Password managers cannot be allowed.
- Claude cannot use OkayTux's own window, so it cannot give itself permissions there. This holds for the included SkyTux,
  not for another one, such as in Claude Code: the list is shared.
- **Whoever is heard can give commands**, also a video. Switch it off when you do not need it. Locking the screen
  switches it off.
- Other programs of yours can press the button too, over D-Bus. The panel always shows when it listens.
- Speech of others in the room goes to Anthropic too while it is on.
- Claude can make mistakes and misunderstand you. Keep an eye on what it does, and check facts it tells you.

## Limits

- It drives Claude Code's terminal interface. A new version of that may break it.
- With a Bluetooth headset, using its microphone lowers the sound quality while it is on. Choose another one in the settings.

## Develop

    ~/.local/share/okaytux/venv/bin/python -m unittest

A tag such as `v0.8.1` builds the packages and publishes a release. The version has to be in `okaytux/__init__.py` and
`extension/metadata.json`, and the notes in `packaging/notes/`.

`./vendor-skytux.sh FOLDER [REVISION]` takes over a newer SkyTux from a git checkout.

## Credits

- **[SkyTux](https://github.com/Yusuf-Yonturk/skytux)** by Yusuf Yontürk and [its contributors](https://github.com/Yusuf-Yonturk/skytux/graphs/contributors)
  does all the seeing, clicking and typing, and asks for your permission. OkayTux would not exist without it. If you want
  Claude to use your desktop without the voice, or on KDE Plasma or Hyprland, use SkyTux itself. The copy included here has
  small changes, listed in [vendor/skytux](vendor/skytux/README.md); two of them are offered back to SkyTux.
- [Silero VAD](https://github.com/snakers4/silero-vad) hears when someone speaks.
- [Piper](https://github.com/OHF-Voice/piper1-gpl) and the makers of its voices read the answers out.

OkayTux is independent. The author of SkyTux does not maintain it, so please report problems here. It is not affiliated with
Anthropic or OpenAI either. It starts the Claude Code you installed, unmodified, with your own sign-in, which it never sees.

## Licence

GPL-3.0-or-later, like SkyTux and Piper.
