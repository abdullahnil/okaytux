"""Looks for a newer release on GitHub and installs its package. Only the standard library: the panel's program uses it too."""
import json
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from . import VERSION
from .config import DATA
from .parts import Failed, fetch

RELEASES = "https://github.com/abdullahnil/okaytux/releases"
STATE = DATA / "update.json"  # when it was last checked, what was the newest then, and which version the panel announced
EVERY = 24 * 3600
# How to ask whether a package owns a file, the name of the package in a release, and how to install it.
PACKAGES = (
    (("rpm", "-qf"), "okaytux.rpm", ("dnf", "install", "-y")),
    (("dpkg", "-S"), "okaytux.deb", ("apt-get", "install", "-y")),
    (("pacman", "-Qo"), "okaytux.pkg.tar.zst", ("pacman", "-U", "--noconfirm")),
)
REFUSED = 126  # pkexec, when its question for the password is closed


def _open(address, method="GET"):
    request = urllib.request.Request(address, method=method, headers={"User-Agent": "okaytux"})
    return urllib.request.urlopen(request, timeout=30)


def _state():
    try:
        state = json.loads(STATE.read_text("utf-8"))
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def _remember(**changes):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    part = STATE.with_suffix(".part")
    part.write_text(json.dumps({**_state(), **changes}), "utf-8")
    part.replace(STATE)


def newer(version):
    numbers = lambda text: tuple(map(int, text.split(".")))
    return numbers(version) > numbers(VERSION)


def latest():
    """The newest version. The address of the latest release leads to the one with its number; unlike GitHub's API, it has
    no limit that everybody behind the same VPN shares."""
    with _open(f"{RELEASES}/latest", "HEAD") as answer:
        found = re.fullmatch(re.escape(RELEASES) + r"/tag/v(\d+\.\d+\.\d+)", answer.geturl())
    if not found:
        raise Failed("GitHub")
    return found[1]


def check(now=False):
    """The newest version if this one is older, else None. Asks GitHub once a day, or now."""
    state = _state()
    version = state.get("latest")
    if now or not version or not 0 <= time.time() - state.get("checked", 0) < EVERY:
        try:
            version = latest()
        except OSError as error:
            raise Failed(str(error)) from error
        _remember(checked=time.time(), latest=version)
    return version if newer(version) else None


def announce(version):
    """Whether the panel should show a notification: once for every version."""
    if _state().get("announced") == version:
        return False
    _remember(announced=version)
    return True


def package():
    """The name of the package this copy came from and the command to install it, or None for a copy of the source code."""
    file = Path(__file__).resolve()
    if not file.is_relative_to("/usr"):
        return None
    for owner, name, install in PACKAGES:
        if shutil.which(owner[0]) and not subprocess.run([*owner, str(file)], capture_output=True).returncode:
            return name, install
    return None


def install(version, progress=lambda part: None):
    """Downloads the package, compares its checksum and gives it to the package manager, for which polkit asks for the
    password. False if the user refused that."""
    name, command = package()
    address = f"{RELEASES}/download/v{version}"
    with tempfile.TemporaryDirectory(prefix="okaytux-") as folder:
        try:
            with _open(f"{address}/SHA256SUMS") as answer:
                sums = dict(reversed(line.split()) for line in answer.read(10000).decode().splitlines() if line.strip())
        except (OSError, ValueError) as error:
            raise Failed(str(error)) from error
        if name not in sums:
            raise Failed(f"{name}: checksum")
        file = Path(folder, name)
        fetch(f"{address}/{name}", file, sums[name], progress)
        try:
            result = subprocess.run(["pkexec", *command, str(file)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, errors="replace")
        except OSError as error:
            raise Failed(str(error)) from error
    if result.returncode == REFUSED:
        return False
    if result.returncode:
        raise Failed("\n".join(result.stdout.strip().splitlines()[-4:]))
    return True
