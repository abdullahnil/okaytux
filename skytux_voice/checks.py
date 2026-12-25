"""What has to be there before the assistant can work, and how to get it."""
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib

from .session import FOLDER, NotReady, find_claude

OURS = "skytux-voice@abdullahnil.github.io"
SKYTUX = "skytux@yusuf-yonturk.github.io"
CLAUDE_FILE = Path.home() / ".claude.json"
SHELL = ("org.gnome.Shell", "/org/gnome/Shell")


def _call(name, path, interface, method, arguments=None, timeout=3000):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    return bus.call_sync(name, path, interface, method, arguments, None, Gio.DBusCallFlags.NONE, timeout, None).unpack()


def shell_version():
    """GNOME's version, such as 50, or None on another desktop."""
    try:
        version = _call(*SHELL, "org.freedesktop.DBus.Properties", "Get",
                        GLib.Variant("(ss)", ("org.gnome.Shell", "ShellVersion")))[0]
        return int(version.split(".")[0])
    except (GLib.Error, ValueError):
        return None


def has_sound():
    return all(shutil.which(tool) for tool in ("pw-cat", "pw-record", "pw-dump"))


def claude():
    try:
        return find_claude()
    except NotReady:
        return None


def signed_in():
    """Dictation needs a claude.ai account; an API key is not enough."""
    program = claude()
    if program is None:
        return False
    env = {key: value for key, value in os.environ.items() if not key.startswith(("CLAUDE", "ANTHROPIC"))}
    try:
        result = subprocess.run([program, "auth", "status"], capture_output=True, text=True, timeout=20, env=env)
        status = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False
    return bool(status.get("loggedIn")) and status.get("authMethod") == "claude.ai"


def _claude_settings():
    try:
        return json.loads(CLAUDE_FILE.read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def is_skytux(folder):
    return bool(folder) and (Path(folder).expanduser() / "skytux/__main__.py").is_file()


def find_skytux(folder=""):
    """The folder of SkyTux: the chosen one, or the one Claude Code already uses. None if there is none."""
    if is_skytux(folder):
        return str(Path(folder).expanduser())
    settings = _claude_settings()
    servers = [settings.get("mcpServers") or {}]
    servers += [project.get("mcpServers") or {} for project in (settings.get("projects") or {}).values()]
    for each in servers:
        found = ((each.get("skytux") or {}).get("env") or {}).get("PYTHONPATH", "")
        if is_skytux(found):
            return found
    return None


def trusted():
    """Claude Code asks once whether it may work in a folder. This only reads the answer."""
    projects = _claude_settings().get("projects") or {}
    return bool((projects.get(str(FOLDER)) or {}).get("hasTrustDialogAccepted"))


def ask_trust():
    """Runs in a terminal. Shows Claude Code's own question, and closes Claude Code after a yes."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if not key.startswith(("CLAUDE", "ANTHROPIC"))}
    process = subprocess.Popen(
        [find_claude(), "--setting-sources", "", "--tools", "", "--strict-mcp-config", "--no-chrome"], cwd=FOLDER, env=env)
    while process.poll() is None:
        time.sleep(0.4)
        if trusted():
            time.sleep(0.4)
            process.send_signal(signal.SIGTERM)
            process.wait()
            return 0
    return 0 if trusted() else 1


def open_terminal(*command):
    command = [str(part) for part in command]
    for terminal, before in (("xdg-terminal-exec", []), ("ptyxis", ["--new-window", "--"]), ("kgx", ["--"]),
                             ("gnome-terminal", ["--"]), ("konsole", ["-e"]), ("xterm", ["-e"])):
        if shutil.which(terminal):
            subprocess.Popen([terminal, *before, *command], start_new_session=True)
            return True
    return False


# GNOME extensions

def extension_state(uuid):
    """'active', 'off', 'error', 'new' (installed, but GNOME sees it only after the next login) or 'missing'."""
    try:
        info = _call("org.gnome.Shell.Extensions", "/org/gnome/Shell/Extensions", "org.gnome.Shell.Extensions",
                     "GetExtensionInfo", GLib.Variant("(s)", (uuid,)))[0]
    except GLib.Error:
        info = {}
    if info:
        return {1: "active", 3: "error", 4: "error"}.get(int(info.get("state", 0)), "off")
    return "new" if (extension_folder(uuid) / "metadata.json").exists() else "missing"


def extension_folder(uuid):
    return Path(GLib.get_user_data_dir()) / "gnome-shell/extensions" / uuid


def install_extension(uuid, source):
    shutil.copytree(source, extension_folder(uuid), dirs_exist_ok=True)


def enable_extension(uuid):
    """Works for one that GNOME has not seen yet, too: it starts at the next login."""
    settings = Gio.Settings.new("org.gnome.shell")
    enabled = settings.get_strv("enabled-extensions")
    if uuid not in enabled:
        settings.set_strv("enabled-extensions", [*enabled, uuid])
    disabled = settings.get_strv("disabled-extensions")
    if uuid in disabled:
        settings.set_strv("disabled-extensions", [each for each in disabled if each != uuid])
    Gio.Settings.sync()


def microphones():
    """[(name, description)] of the sources PipeWire has."""
    try:
        objects = json.loads(subprocess.run(["pw-dump"], capture_output=True, timeout=5).stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return []
    found = []
    for each in objects:
        properties = (each.get("info") or {}).get("props") or {}
        name = str(properties.get("node.name", ""))
        if properties.get("media.class") == "Audio/Source" and not name.startswith("skytux-voice"):
            found.append((name, properties.get("node.description") or name))
    return found
