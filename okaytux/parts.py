"""Downloads what listening and speaking need. Only the standard library, because nothing else is there yet."""
import hashlib
import shutil
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from .config import DATA
from .voices import ADDRESS

PYTHON = DATA / "venv/bin/python"
REQUIREMENTS = Path(__file__).parent.parent / "requirements.txt"
NEWEST = "3.14"  # the newest Python that everything in the requirements is known to have packages for
INSTALLED = DATA / "venv/requirements.txt"  # a copy, written when everything in it is installed
DETECTOR = DATA / "silero_vad.onnx"
DETECTOR_ADDRESS = "https://github.com/snakers4/silero-vad/raw/v6.0/src/silero_vad/data/silero_vad.onnx"
DETECTOR_SUM = "597d30b3ec076608d059477bb14cfeffdf951bf5cae370d38f65d33bbfe82004"


class Failed(Exception):
    pass


def voice_file(voice):
    return DATA / "voices" / f"{voice.name}.onnx"


def _fits():
    """Whether the packages belong to the Python they are used with. A system upgrade may have brought another one."""
    return PYTHON.exists() and (DATA / "venv/lib" / PYTHON.resolve().name).is_dir()


def packages_ready():
    try:
        return _fits() and INSTALLED.read_bytes() == REQUIREMENTS.read_bytes()
    except OSError:
        return False


def voice_ready(voice):
    # Files get their name only after their checksum was right.
    return voice is None or (voice_file(voice).exists() and Path(f"{voice_file(voice)}.json").exists())


def ready(voice):
    return packages_ready() and DETECTOR.exists() and voice_ready(voice)


def fetch(address, file, checksum, progress=lambda part: None):
    file.parent.mkdir(parents=True, exist_ok=True)
    part = file.with_name(file.name + ".part")
    digest = hashlib.sha256()
    request = urllib.request.Request(address, headers={"User-Agent": "okaytux"})
    try:
        with urllib.request.urlopen(request, timeout=30) as source, part.open("wb") as target:
            size, done = int(source.headers.get("Content-Length") or 0), 0
            while data := source.read(1 << 16):
                target.write(data)
                digest.update(data)
                done += len(data)
                if size:
                    progress(done / size)
    except OSError as error:
        raise Failed(str(error)) from error
    if digest.hexdigest() != checksum:
        part.unlink()
        raise Failed(f"{file.name}: checksum")
    part.replace(file)


def _run(*command):
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if result.returncode:
        raise Failed("\n".join(result.stdout.strip().splitlines()[-4:]))


def install_packages():
    if packages_ready():
        return
    DATA.mkdir(parents=True, exist_ok=True)
    uv = shutil.which("uv")
    if not _fits():
        version = subprocess.run(["/usr/bin/python3", "-c", "import sys; print(sys.version_info[1])"],
                                 capture_output=True, text=True).stdout
        if uv:
            # Arch has a new Python months before others do; uv can bring the one that is needed.
            new = int(version or 0) > int(NEWEST.split(".")[1])
            _run("env", "UV_PYTHON_DOWNLOADS=automatic", uv, "venv", "-q", "--clear",
                 "--python", NEWEST if new else "/usr/bin/python3", str(DATA / "venv"))
        else:
            _run("/usr/bin/python3", "-m", "venv", "--clear", str(DATA / "venv"))
    if uv:
        _run(uv, "pip", "install", "-q", "--python", str(PYTHON), "-r", str(REQUIREMENTS))
    else:
        _run(str(PYTHON), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(REQUIREMENTS))
    INSTALLED.write_bytes(REQUIREMENTS.read_bytes())


def install_detector(progress=lambda part: None):
    if not DETECTOR.exists():
        fetch(DETECTOR_ADDRESS, DETECTOR, DETECTOR_SUM, progress)


def install_voice(voice, progress=lambda part: None):
    if voice_ready(voice):
        return
    address = ADDRESS + urllib.parse.quote(f"{voice.folder}/{voice.name}.onnx")
    file = voice_file(voice)
    fetch(address + ".json", Path(f"{file}.json"), voice.settings)
    fetch(address, file, voice.model, progress)
