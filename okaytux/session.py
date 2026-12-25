"""A Claude Code session in a terminal nobody sees. Its own dictation turns the speech into text."""
import fcntl
import json
import os
import pty
import select
import shlex
import shutil
import signal
import struct
import sys
import termios
import threading
import time
from pathlib import Path

from .config import DATA, skytux

FOLDER = DATA / "session"
COLUMNS, ROWS = 160, 50
HOOKS = ("SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop", "StopFailure")
TRUST = "Trust this folder"

INSTRUCTIONS = """\
You are OkayTux, a voice assistant on the user's Linux desktop. You hear the user through dictation and your replies are read \
out by a speech synthesizer. In silent mode they appear for a few seconds as text on the screen instead.
- Reply in the user's language, in one or two short spoken sentences. No Markdown, lists, code, addresses or emoji.
- Work on the desktop with the skytux tools only. The user watches the screen, so do not describe what is visible there.
- Dictation makes mistakes. Go by what is meant, and ask when an action depends on a word that makes no sense.
- The microphone also hears others, and videos. If something is clearly not meant for you, do nothing and reply with a \
single dot.
- Before you send, buy, delete, publish or change a setting, say what you are about to do and wait for a yes.
- If a permission window is open, ask the user to answer it with the mouse. A spoken yes does not count there."""


class NotReady(Exception):
    """Claude Code cannot be used. The text is a key of the messages in __main__."""


def find_claude():
    found = shutil.which("claude", path=os.pathsep.join(
        [os.environ.get("PATH", ""), str(Path.home() / ".local/bin"), "/usr/local/bin"]))
    if found is None:
        raise NotReady("no_claude")
    return found


def command(settings, hooks, resume=None):
    hook = shlex.join([sys.executable, "-I", str(Path(__file__).with_name("hook.py")), hooks])
    server = {"command": "/usr/bin/python3", "args": ["-P", "-B", "-m", "skytux"],
              "env": {"PYTHONPATH": str(skytux(settings))}}
    own = {
        "voice": {"enabled": True, "mode": "tap"},
        "language": settings["language"],
        "promptSuggestionEnabled": False,
        "hooks": {name: [{"hooks": [{"type": "command", "command": hook, "timeout": 10}]}] for name in HOOKS},
    }
    arguments = [
        find_claude(),
        # Nothing of the user's: no plugins, connectors, files or shell. A voice in the room must not reach them.
        "--setting-sources", "", "--strict-mcp-config", "--tools", "", "--no-chrome",
        "--disable-slash-commands",
        "--mcp-config", json.dumps({"mcpServers": {"skytux": server}}),
        "--allowedTools", "mcp__skytux", "--permission-mode", "dontAsk",
        "--settings", json.dumps(own), "--append-system-prompt", INSTRUCTIONS,
    ]
    for option in ("model", "effort"):
        if settings[option]:
            arguments += [f"--{option}", settings[option]]
    if resume:
        arguments += ["--resume", resume]
    return arguments


def environment(microphone):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("CLAUDE", "ANTHROPIC"))}
    env.update(TERM="xterm-256color", PIPEWIRE_ALSA=f'{{ target.object = "{microphone}" node.dont-reconnect = true }}',
               PULSE_SOURCE=microphone)
    return env


class Session:
    def __init__(self, settings, microphone, hooks, on_exit, resume=None):
        import pyte  # not there yet when the window uses this module

        arguments = command(settings, hooks, resume)
        env = environment(microphone)
        FOLDER.mkdir(parents=True, exist_ok=True)
        self._screen = pyte.Screen(COLUMNS, ROWS)
        self._stream = pyte.ByteStream(self._screen)
        self._lock = threading.Lock()
        self._closing = False
        self._on_exit = on_exit
        self.pid, self._terminal = pty.fork()
        if self.pid == 0:
            try:
                os.chdir(FOLDER)
                os.execve(arguments[0], arguments, env)
            finally:
                os._exit(127)
        fcntl.ioctl(self._terminal, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLUMNS, 0, 0))
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:
            try:
                select.select([self._terminal], [], [])
                data = os.read(self._terminal, 65536)
            except (OSError, ValueError):
                break
            if not data:
                break
            with self._lock:
                self._stream.feed(data)
        if not self._closing:
            self._on_exit()

    def lines(self):
        with self._lock:
            return [line.rstrip() for line in self._screen.display]

    def shows(self, text):
        return any(text in line for line in self.lines())

    @property
    def recording(self):
        return self.shows("● REC")

    @property
    def prompt(self):
        return prompt(self.lines())

    def press(self, keys):
        try:
            os.write(self._terminal, keys)
        except OSError:
            pass

    def wait(self, condition, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if condition():
                return True
            time.sleep(0.03)
        return bool(condition())

    def close(self):
        self._closing = True
        for number, patience in ((signal.SIGTERM, 3), (signal.SIGKILL, 1)):
            try:
                os.kill(self.pid, number)
            except ProcessLookupError:
                break
            end = time.monotonic() + patience
            while time.monotonic() < end:
                try:
                    if os.waitpid(self.pid, os.WNOHANG)[0]:
                        return
                except ChildProcessError:
                    return
                time.sleep(0.05)


def prompt(lines):
    """The text in the input box: from the last ❯ that follows a line, to the next line."""
    rule = "─" * 20
    for number in range(len(lines) - 1, 0, -1):
        if lines[number].startswith("❯") and lines[number - 1].startswith(rule):
            text = [lines[number][1:]]
            for line in lines[number + 1:]:
                if line.startswith(rule):
                    break
                text.append(line)
            text = " ".join(part.strip() for part in text).strip(" █▁▂▃▄▅▆▇")
            return "" if text.startswith('Try "') else text
    return ""
