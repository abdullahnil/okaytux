# SkyTux Voice

Talk with Claude Code about your GNOME desktop. A button in the panel switches it on; from then on you just speak.
Claude works in your windows through [SkyTux](https://github.com/Yusuf-Yonturk/skytux) and answers aloud.

This is a companion to SkyTux, not a part of it.

## How it works

1. A small model (Silero VAD) finds speech in the microphone **on your computer**.
2. Only that speech goes to a Claude Code session without a window. Its own `/voice` dictation, on Anthropic's servers,
   turns it into text. No graphics card is needed.
3. Claude acts through SkyTux.
4. Piper reads the answer out, on your computer. The microphone is ignored meanwhile.

Say "dur", "iptal" or "stop" while Claude works to interrupt it. A click on the button ends everything.
A conversation is remembered for 30 minutes after that.

## Install

Needs GNOME 50, PipeWire, Python 3.11+, SkyTux with its GNOME extension, and Claude Code signed in with a **claude.ai
account**. Dictation does not work with an API key.

    ./install.sh /path/to/skytux
    skytux-voice setup        # answer Yes once, then /exit

Then log out and in, and enable the extension `skytux-voice@abdullahnil.github.io`.

## Settings

`~/.config/skytux-voice/config.json`, all optional:

| Key | Default | |
| - | - | - |
| `language` | that of the desktop | What you speak, such as `tr` |
| `speaker` | `tr_TR-dfki-medium` | A Piper voice in `~/.local/share/skytux-voice/voices`; `""` for silence. Only the Turkish one is installed. |
| `model`, `effort` | `sonnet`, `low` | Passed to Claude Code |
| `microphone` | the default one | The name of a PipeWire source (`pactl list short sources`) |
| `pause` | `1.0` | Seconds of silence that end a sentence |
| `idle_minutes` | `5` | Switches itself off after this long without speech; `0` never |
| `skytux` | | The folder of SkyTux |

## Safety

- The session has SkyTux's four tools and nothing else: no shell, files, browser extension, plugins or connectors.
- SkyTux still asks in its own window before an application is used. Only a click answers it, never a voice.
- **Whoever is heard can give commands**, also a video. Switch it off when you do not need it. Locking the screen
  switches it off.
- Speech of others in the room goes to Anthropic too while it is on.

## Limits

- It drives Claude Code's terminal interface. A new version of that may break it.
- With a Bluetooth headset, using its microphone lowers the sound quality while it is on. Set `microphone` to another one.
- The voice `tr_TR-dfki-medium` is licensed CC BY-NC-SA 4.0: not for commercial use.

## Develop

    ~/.local/share/skytux-voice/venv/bin/python -m unittest
