"""Which applications Claude may use without a question. The list is SkyTux's own, in ~/.config/skytux/allowed."""
import sys
from dataclasses import dataclass

from . import config

sys.path.append(str(config.INCLUDED))
from skytux import consent  # noqa: E402
from skytux.policy import EVERYTHING, tier  # noqa: E402

KINDS = (("terminal", {"TerminalEmulator"}), ("files", {"FileManager"}), ("code", {"IDE", "TextEditor", "Development"}))


@dataclass(frozen=True)
class App:
    title: str
    names: frozenset  # what its windows may call themselves
    kind: str  # terminal, files, code or system; empty for an ordinary one


def kind(categories):
    """What makes a risky application risky."""
    given = set((categories or "").split(";"))
    return next((name for name, signs in KINDS if signs & given), "system")


def installed():
    """The applications in the menu that SkyTux can use."""
    from gi.repository import Gio

    found = {}
    for info in Gio.AppInfo.get_all():
        identity = (info.get_id() or "").removesuffix(".desktop")
        window = info.get_startup_wm_class() or identity
        tiers = {tier(identity), tier(window)}
        if info.should_show() and "never" not in tiers:
            names = frozenset((identity.casefold(), window.casefold()))
            found[names] = App(info.get_display_name(), names, kind(info.get_categories()) if "risky" in tiers else "")
    return sorted(found.values(), key=lambda app: app.title.casefold())


def load():
    return consent.load()


def change(allow=(), forget=()):
    """SkyTux adds to the same file, so it is read again every time."""
    path = consent._file()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    draft = path.with_suffix(".new")
    draft.write_text("".join(f"{name}\n" for name in sorted((load() - set(forget)) | set(allow))), "utf-8")
    draft.chmod(0o600)
    draft.replace(path)
