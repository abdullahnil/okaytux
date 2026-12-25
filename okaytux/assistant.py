"""Run by the button in the panel, as "okaytux listen". It listens until its standard input closes, and reports as lines of JSON."""
import json
import os
import queue
import signal
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

from . import config, updates
from .session import TRUST, NotReady, Session
from .voices import VOICES

RESUME = 30 * 60  # seconds a conversation is remembered after the button was switched off

STOP_WORDS = {"dur", "durdur", "iptal", "iptal et", "vazgeç", "bekle", "stop", "cancel", "wait"}

MESSAGES = {
    "no_claude": ("Claude Code was not found.", "Claude Code bulunamadı."),
    "trust": ("The setup is not finished.", "Kurulum tamamlanmamış."),
    "start": ("Claude Code did not start.", "Claude Code başlamadı."),
    "ended": ("Claude Code ended unexpectedly.", "Claude Code beklenmedik şekilde kapandı."),
    "dictation": ("Claude Code did not start its dictation.", "Claude Code dikteyi başlatmadı."),
    "microphone": ("The microphone was lost.", "Mikrofon bağlantısı koptu."),
    "failed": ("Claude could not answer.", "Claude yanıt veremedi."),
    "idle": ("Switched off, because nobody spoke.", "Konuşma olmadığı için kapandı."),
}


def is_stop(text):
    return text.lower().replace("İ".lower(), "i").strip(" .!,?") in STOP_WORDS


def step(tool, given):
    """What a call of one of SkyTux's tools does, for the panel."""
    name = tool.rpartition("__")[2]
    if name == "open":
        return {"name": "open", "app": str(given.get("app", ""))[:40]}
    if name != "act":
        return {"name": "look"}
    done = [part.get("do") for part in given.get("steps") or [] if isinstance(part, dict)]
    done = [part for part in done if part in ("click", "drag", "scroll", "type", "key")]
    mouse = [part for part in done if part in ("click", "drag", "scroll")]
    return {"name": (mouse + done + ["look"])[0], "mouse": (mouse + [None])[0]}


class Assistant:
    def __init__(self, settings, report):
        self.settings = settings
        self._report = report
        self.events = queue.SimpleQueue()
        self._submitted = threading.Event()
        self._folder = tempfile.TemporaryDirectory(prefix="okaytux-", dir=os.environ.get("XDG_RUNTIME_DIR"))
        self._memory = Path(os.environ.get("XDG_RUNTIME_DIR") or self._folder.name) / "okaytux.last"
        self._session = self._relay = self._ears = self._mouth = None
        self._id = None
        self._state = None
        self._busy = False  # Claude is working
        self._silent = not settings["speak"]
        self._dropping = False  # this sentence did not reach Claude Code

    def message(self, key):
        return MESSAGES[key][self.settings["language"] == "tr"]

    def state(self, name, **more):
        self._state = name
        self._report({"state": name, **more})

    def rest(self):
        self.state("thinking" if self._busy else "listening")

    # Claude Code's hooks

    def _serve_hooks(self):
        self._hooks = socket.socket(socket.AF_UNIX)
        path = f"{self._folder.name}/hooks"
        self._hooks.bind(path)
        self._hooks.listen()
        threading.Thread(target=self._read_hooks, daemon=True).start()
        return path

    def _read_hooks(self):
        while True:
            try:
                connection, _ = self._hooks.accept()
                with connection:
                    connection.settimeout(5)
                    data = b"".join(iter(lambda: connection.recv(65536), b""))
                hook = json.loads(data)
            except (OSError, ValueError):
                if self._hooks.fileno() < 0:
                    return
                continue
            if hook.get("hook_event_name") == "UserPromptSubmit":
                self._submitted.set()
            self.events.put(("hook", hook))

    # Life

    def _last(self):
        try:
            if time.time() - self._memory.stat().st_mtime < RESUME:
                return self._memory.read_text("utf-8").strip() or None
        except OSError:
            pass
        return None

    def start(self):
        self.state("starting")
        from .ears import Ears, Relay
        from .mouth import Mouth

        hooks = self._serve_hooks()
        name = f"okaytux-{os.getpid()}"
        self._relay = Relay(name, lambda: self.events.put(("delivered", None)))
        voice = VOICES.get(self.settings["language"])
        self._mouth = Mouth(voice and voice.name)
        if not self._silent:
            self._mouth.load()
        ready = lambda: self._id or self._session.shows(TRUST)
        for resume in dict.fromkeys((self._last(), None)):
            self._session = Session(self.settings, name, hooks, lambda: self.events.put(("ended", None)), resume)
            # The session's first hook tells its id.
            end = time.monotonic() + 20
            ended = False
            while not ready() and not ended and time.monotonic() < end:
                try:
                    kind, value = self.events.get(timeout=0.05)
                except queue.Empty:
                    continue
                if kind == "quit":
                    raise SystemExit(0)
                if kind == "silent":
                    self._silent = value
                if kind == "hook":
                    self._on_hook(value)
                ended = kind == "ended"
            if ready():
                break
            self._session.close()
        if self._session.shows(TRUST):
            raise NotReady("trust")
        if not self._id or not self._session.wait(lambda: self._session.shows("❯"), 10):
            raise NotReady("start")
        self._ears = Ears(self._relay, lambda kind: self.events.put((kind, None)),
                          lambda level: self._report({"level": level}),
                          self.settings["pause"], self.settings["microphone"])
        self.rest()

    def run(self):
        heard = time.monotonic()
        idle = self.settings["idle_minutes"] * 60
        while True:
            try:
                kind, value = self.events.get(timeout=1)
            except queue.Empty:
                if idle and self._state == "listening" and time.monotonic() - heard > idle:
                    self.state("off", said=self.message("idle"))
                    return
                continue
            heard = time.monotonic()
            if kind == "quit":
                return
            if kind == "ended":
                raise NotReady("ended")
            if kind == "lost":
                raise NotReady("microphone")
            if kind == "start":
                self._on_start()
            elif kind == "end" and self._dropping:
                self._dropping = False
                self._relay.clear()
                self.rest()
            elif kind == "delivered":
                self._on_delivered()
            elif kind == "hook":
                self._on_hook(value)
            elif kind == "silent":
                self._silent = value
                if value and self._state == "speaking":
                    self._mouth.hush()
            elif kind == "spoken":
                self._ears.mute(False)
                self.rest()

    def close(self):
        for part in (self._mouth, self._ears, self._session, self._relay):
            if part is not None:
                part.close()
        if self._id:
            self._memory.write_text(self._id, "utf-8")
        if hasattr(self, "_hooks"):
            self._hooks.close()
        self._folder.cleanup()

    # Speech

    def _on_start(self):
        self.state("hearing")
        session = self._session
        if session.prompt:
            session.press(b"\x15")  # ctrl+u: space records only in an empty box
            session.wait(lambda: not session.prompt, 0.5)
        for _ in range(2):
            session.press(b" ")
            if session.wait(lambda: session.recording, 2):
                self._relay.open.set()
                return
        self._dropping = True
        self._report({"error": self.message("dictation")})

    def _on_delivered(self):
        session = self._session
        time.sleep(0.25)  # what is still on its way from the relay to Claude Code
        self._submitted.clear()
        session.press(b" ")
        session.wait(lambda: not session.recording, 5)
        # Three words or more are sent by Claude Code itself.
        text = ""
        if not session.wait(self._submitted.is_set, 0.8):
            text = session.prompt
        if text and is_stop(text):
            session.press(b"\x15")
            if self._busy:
                session.wait(lambda: not session.prompt, 0.5)
                session.press(b"\x1b")
                self._busy = False
            self._report({"heard": text})
        elif text:
            session.press(b"\r")
            session.wait(lambda: self._submitted.is_set() or not session.prompt, 2)
        if self._submitted.is_set():
            self._busy = True
        if self._state == "hearing":
            self.rest()

    # Claude

    def _on_hook(self, hook):
        kind = hook.get("hook_event_name")
        if kind == "SessionStart":
            self._id = hook.get("session_id")
        elif kind == "UserPromptSubmit":
            self._busy = True
            self.state("thinking", heard=hook.get("prompt", ""))
        elif kind == "PreToolUse":
            self._busy = True
            self._report({"step": step(hook.get("tool_name", ""), hook.get("tool_input") or {})})
        elif kind == "PostToolUse":
            self._report({"step": None})
        elif kind in ("Stop", "StopFailure"):
            self._busy = False
            self._report({"step": None})
            text = hook.get("last_assistant_message") or ""
            if kind == "StopFailure":
                text = text or self.message("failed")
                self._report({"error": text})
            if self._state == "hearing":  # the user has gone on talking; do not talk over them
                self._report({"said": text, "silent": True})
            elif text.strip(" ."):
                self._say(text)
            else:
                self.rest()

    def _say(self, text):
        if self._silent or not self._mouth.able:
            self.state("thinking" if self._busy else "listening", said=text, silent=True)
            return
        self._ears.mute(True)
        self.state("speaking", said=text)

        def speak():
            try:
                self._mouth.say(text)
                time.sleep(0.3)  # the end of the sound in the room
            finally:
                self.events.put(("spoken", None))

        threading.Thread(target=speak, daemon=True).start()


def tell_update(report):
    """Lets the panel offer a newer version. The conversation does not wait for the answer, nor does it need one."""
    try:
        version = updates.check()
        report({"update": version, "announce": bool(version) and updates.announce(version)})
    except (updates.Failed, OSError):
        pass


def main():
    settings = config.load()
    lock = threading.Lock()

    def report(data):
        with lock:
            try:
                print(json.dumps(data, ensure_ascii=False), flush=True)
            except OSError:
                pass

    assistant = Assistant(settings, report)

    def quit(*_):
        assistant.events.put(("quit", None))

    def watch():
        # Not sys.stdin: Python cannot exit while a thread waits in it.
        # The panel also says here when the silent mode changes.
        while data := os.read(0, 1024):
            for word in data.split():
                if word in (b"silent", b"speak"):
                    assistant.events.put(("silent", word == b"silent"))
        quit()

    signal.signal(signal.SIGTERM, quit)
    signal.signal(signal.SIGINT, quit)
    threading.Thread(target=watch, daemon=True).start()
    if settings["updates"]:
        threading.Thread(target=tell_update, args=(report,), daemon=True).start()
    try:
        assistant.start()
        assistant.run()
    except NotReady as problem:
        # The panel opens the assistant for the setup when something of it is missing.
        report({"state": "off", "error": assistant.message(str(problem)), "setup": str(problem) in ("trust", "no_claude")})
        return 1
    finally:
        assistant.close()
    report({"state": "off"})
    return 0

