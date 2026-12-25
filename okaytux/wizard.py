"""The setup assistant."""
import subprocess
from pathlib import Path

from gi.repository import Adw, GLib, Gtk

from . import checks, config, parts
from .permissions import Permissions
from .text import _, use
from .voices import VOICES
from .widgets import APP, LanguageRow, MicrophoneRows, SilentRow, background, button, say

SAFETY = (
    ("security-high-symbolic", "Only SkyTux's four tools: no files, no terminal, no browser extension"),
    ("input-mouse-symbolic", "SkyTux asks you before each application you have not allowed, and only a click counts"),
    ("audio-input-microphone-symbolic", "Whoever is heard can give commands, so switch it off when you do not need it"),
    ("network-transmit-symbolic", "Speech goes to Anthropic to become text"),
    ("dialog-warning-symbolic", "Claude can make mistakes, so keep an eye on what it does"),
)


def complete(settings):
    """Whether the assistant can start: everything the setup does has been done."""
    voice = VOICES.get(settings["language"]) if settings["speak"] else None
    return bool(checks.claude() and checks.trusted() and parts.ready(voice)
                and all(checks.extension_state(each) in ("active", "new") for each in (checks.OURS, checks.SKYTUX)))


class CheckRow(Adw.ActionRow):
    def __init__(self, title):
        super().__init__(title=title)
        self._icon = Gtk.Image(icon_name="content-loading-symbolic")
        self.add_prefix(self._icon)
        self._button = None

    def show(self, good, text, label=None, action=None):
        self.set_subtitle(text)
        self._icon.set_from_icon_name("object-select-symbolic" if good else "dialog-warning-symbolic")
        self._icon.set_css_classes(["success" if good else "warning"])
        if self._button:
            self.remove(self._button)
            self._button = None
        if label:
            self._button = button(label, action)
            self.add_suffix(self._button)


class Wizard(Adw.Bin):
    def __init__(self, window, finished):
        super().__init__()
        self._window = window
        self._finished = finished
        self.settings = config.load()
        self._pages = Adw.NavigationView()
        self._timer = 0
        self._checking = False
        self.set_child(self._pages)
        self._pages.connect("notify::visible-page", lambda *_args: self._visit())
        self._pages.push(self._welcome())
        self.connect("unrealize", lambda _self: self._unwatch())

    # Pages

    def _page(self, tag, title, text, content, following=None, label=None, first=False):
        """A page with a heading, its content, and the button to the next page."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18, margin_top=12, margin_bottom=24,
                      margin_start=12, margin_end=12)
        if title:
            box.append(Gtk.Label(label=title, css_classes=["title-1"], wrap=True, justify=Gtk.Justification.CENTER))
        if text:
            box.append(Gtk.Label(label=text, wrap=True, justify=Gtk.Justification.CENTER, css_classes=["dim-label"]))
        for widget in content:
            box.append(widget)
        forward = button(label or _("Continue"), lambda: self._next(following), "pill", "suggested-action")
        forward.set_halign(Gtk.Align.CENTER)
        forward.set_margin_bottom(24)
        view = Adw.ToolbarView(content=Gtk.ScrolledWindow(
            vexpand=True, hscrollbar_policy=Gtk.PolicyType.NEVER,
            child=Adw.Clamp(maximum_size=520, child=box, valign=Gtk.Align.CENTER if first else Gtk.Align.START)))
        view.add_top_bar(Adw.HeaderBar(show_title=False))
        view.add_bottom_bar(forward)
        page = Adw.NavigationPage(title=title or _("Welcome"), tag=tag, child=view)
        page.forward = forward
        return page

    def _next(self, following):
        if following:
            self._pages.push(following())
        else:
            self._finished()

    def _welcome(self):
        text = (_("Click the button in the top bar and just speak. Claude does it in your windows and answers aloud.")
                + "\n\n" + _("This assistant sets everything up in a few minutes."))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.append(Gtk.Image(icon_name=APP, pixel_size=160))
        box.append(Gtk.Label(label=_("Talk with your computer"), css_classes=["title-1"], wrap=True,
                             justify=Gtk.Justification.CENTER))
        box.append(Gtk.Label(label=text, wrap=True, justify=Gtk.Justification.CENTER))
        return self._page("welcome", "", "", [box], self._needs, _("Get started"), first=True)

    def _needs(self):
        group = Adw.PreferencesGroup()
        self._rows = {}
        for name, title in (("desktop", "GNOME 50, 51"), ("sound", _("Sound")), ("claude", "Claude Code"),
                            ("account", _("Claude account")), ("skytux", "SkyTux"),
                            ("extension", _("SkyTux extension"))):
            self._rows[name] = CheckRow(title)
            group.add(self._rows[name])
        page = self._page("needs", _("What you need"), _("Checked again by itself while this page is open."),
                          [group], self._speech)
        page.forward.set_sensitive(False)
        return page

    def _speech(self):
        settings = self.settings
        silent = SilentRow(settings["language"], not settings["speak"], lambda active: self._save(speak=not active))

        def language(code):
            self._save(language=code)
            silent.show_language(code)

        first = Adw.PreferencesGroup()
        first.add(LanguageRow(settings["language"], language))
        first.add(silent.row)
        rows = MicrophoneRows(settings["microphone"], lambda name: self._save(microphone=name))
        second = Adw.PreferencesGroup(
            description=_("With a Bluetooth headset, music sounds worse while its microphone is on."))
        second.add(rows.choice)
        second.add(rows.test)
        return self._page("speech", _("Language and voice"), _("What you speak, and what Claude answers in."),
                          [first, second], self._download)

    def _download(self):
        voice = self._voice()
        group = Adw.PreferencesGroup()
        self._steps = []
        for title, text, work, ready in (
            (_("Speech software"), "Piper, ONNX Runtime · ~180 MB",
             lambda progress: parts.install_packages(), parts.packages_ready),
            (_("Speech detection"), _("Finds speech on your computer, so the rest of the room is not sent"),
             parts.install_detector, parts.DETECTOR.exists),
            (_("Voice"), f"{voice.name} · {voice.size // 10**6} MB" if voice else "",
             lambda progress: parts.install_voice(voice, progress), lambda: parts.voice_ready(voice)),
        ):
            if not text:
                continue
            row = Adw.ActionRow(title=title, subtitle=text)
            bar = Gtk.ProgressBar(valign=Gtk.Align.CENTER, width_request=110, visible=False)
            state = Gtk.Label(label=_("Waiting"), css_classes=["dim-label"])
            row.add_suffix(bar)
            row.add_suffix(state)
            group.add(row)
            self._steps.append((row, bar, state, work, ready))
        self._problem = Gtk.Label(wrap=True, selectable=True, css_classes=["error"], visible=False)
        self._again = button(_("Try again"), lambda: self._install(), "pill")
        self._again.set_halign(Gtk.Align.CENTER)
        self._again.set_visible(False)
        self._hear = button(_("Hear the voice"), self._play, "pill")
        self._hear.set_halign(Gtk.Align.CENTER)
        self._hear.set_visible(False)
        page = self._page("download", _("Download"), _("Every model file is checked after the download."),
                          [group, self._problem, self._again, self._hear], self._trust)
        page.forward.set_sensitive(False)
        self._download_page = page
        return page

    def _trust(self):
        self._trust_row = CheckRow("Claude Code")
        group = Adw.PreferencesGroup()
        group.add(self._trust_row)
        facts = Adw.PreferencesGroup(title=_("Good to know"))
        for icon, text in SAFETY:
            row = Adw.ActionRow(title=_(text), title_lines=0)
            row.add_prefix(Gtk.Image(icon_name=icon))
            facts.add(row)
        page = self._page("trust", _("Your permission"),
                          _("Claude Code asks once whether it may work in the assistant's own, empty folder. "
                            "Choose “Yes, I trust this folder”."), [group, facts], self._permissions)
        page.forward.set_sensitive(False)
        return page

    def _permissions(self):
        return self._page("permissions", _("What may Claude use?"),
                          _("SkyTux asks you when Claude needs an application for the first time. You can answer some of these "
                            "questions now, or change nothing here."), Permissions(self._window).groups, self._ready)

    def _ready(self):
        loaded = all(checks.extension_state(each) == "active" for each in (checks.OURS, checks.SKYTUX))
        text = (_("Click the penguin in the top bar and say:") if loaded else
                _("Log out and in once, so that GNOME loads the extensions. Then click the penguin in the top bar and say:"))
        content = [Gtk.Image(icon_name="object-select-symbolic", pixel_size=72, css_classes=["success"]), examples()]
        if not loaded:
            leave = button(_("Log out…"), lambda: subprocess.Popen(["gnome-session-quit", "--logout"]), "pill")
            leave.set_halign(Gtk.Align.CENTER)
            content.append(leave)
        return self._page("ready", _("All set"), text, content, None, _("Finish"))

    # What the pages do

    def _save(self, **changes):
        self.settings = config.save(changes)
        use(self.settings["language"])

    def _voice(self):
        return VOICES.get(self.settings["language"]) if self.settings["speak"] else None

    def _visit(self):
        self._unwatch()
        page = self._pages.get_visible_page()
        tag = page and page.get_tag()
        if tag == "needs":
            self._watch(self._check_needs, self._show_needs, 2500)
        elif tag == "download":
            self._install()
        elif tag == "trust":
            self._watch(checks.trusted, self._show_trust, 1000)
        elif tag == "ready":
            checks.enable_extension(checks.OURS)

    def _watch(self, look, show, interval):
        """Looks now and then again and again, in the background, while the page is open."""
        page = self._pages.get_visible_page()
        self._checking = False

        def shown(result):
            self._checking = False
            if self._pages.get_visible_page() is page:
                show(page, result)

        def failed(error):
            self._checking = False
            print(f"okaytux: {error}")

        def again():
            if not self._checking:
                self._checking = True
                background(look, shown, failed)
            return True

        again()
        self._timer = GLib.timeout_add(interval, again)

    def _unwatch(self):
        if self._timer:
            GLib.source_remove(self._timer)
            self._timer = 0

    def _check_needs(self):
        skytux = config.skytux(self.settings)
        return {"desktop": checks.shell_version(), "sound": checks.has_sound(), "claude": checks.claude(),
                "account": checks.signed_in(), "skytux": checks.skytux_works(skytux),
                "extension": checks.extension_state(checks.SKYTUX),
                "differs": checks.extension_differs(checks.SKYTUX, skytux / "gnome-extension")}

    def _show_needs(self, page, found):
        rows = self._rows
        version = found["desktop"]
        rows["desktop"].show(bool(version and version in checks.VERSIONS), _("Version {n} is running").format(n=version) if version
                             else _("This desktop is not supported"))
        rows["sound"].show(found["sound"], _("PipeWire is there") if found["sound"] else
                           _("Install the package pipewire-utils (Fedora), pipewire-bin (Ubuntu) or pipewire-audio (Arch)"))
        if found["claude"]:
            rows["claude"].show(True, _("Installed"))
        else:
            rows["claude"].show(False, _("Not installed"), _("How to install"),
                                lambda: self._open("https://code.claude.com/docs/en/setup"))
        if found["account"]:
            rows["account"].show(True, _("Signed in with claude.ai"))
        else:
            # Signing in stays between the user and Claude Code: this app neither offers it nor sees it.
            rows["account"].show(False, _("Dictation needs a claude.ai account. Run “claude” in a terminal and sign in there"))
        if found["skytux"]:
            rows["skytux"].show(True, self.settings["skytux"] or _("By Yusuf Yontürk, included in this app"))
        else:
            command = checks.install_packages_command()
            rows["skytux"].show(False, _("Packages are missing") + (f": {' '.join(command)}" if command else ""),
                                _("Install") if command else None, lambda: checks.open_terminal(*command))
        state = found["extension"]
        there = state in ("active", "new")
        if there and found["differs"]:
            rows["extension"].show(True, _("Another version than the included one is installed"), _("Replace"),
                                   lambda: self._install_skytux_extension("differs"))
        elif there:
            rows["extension"].show(True, _("Installed"))
        else:
            rows["extension"].show(False, _("Not installed") if state == "missing" else _("Switched off"), _("Switch on"),
                                   lambda: self._install_skytux_extension(state))
        page.forward.set_sensitive(bool(version and version in checks.VERSIONS and found["sound"] and found["claude"]
                                        and found["account"] and found["skytux"] and there))

    def _open(self, address):
        Gtk.UriLauncher(uri=address).launch(self._window, None, None)

    def _install_skytux_extension(self, state):
        if state in ("missing", "differs"):
            checks.install_extension(checks.SKYTUX, config.skytux(self.settings) / "gnome-extension")
        checks.enable_extension(checks.SKYTUX)
        if state == "differs":
            self._window.toast(_("GNOME loads it when you log in the next time"))

    def _install(self):
        self._problem.set_visible(False)
        self._again.set_visible(False)
        steps = iter(self._steps)

        def step():
            current = next(steps, None)
            if current is None:
                self._download_page.forward.set_sensitive(True)
                self._hear.set_visible(self._voice() is not None)
                return
            _row, bar, state, work, ready = current
            running = [True]

            def finish(_result=None):
                running[0] = False
                bar.set_visible(False)
                state.set_label(_("Ready"))
                state.set_css_classes(["success"])
                step()

            def failed(error):
                running[0] = False
                bar.set_visible(False)
                state.set_label(_("Waiting"))
                self._problem.set_label(str(error))
                self._problem.set_visible(True)
                self._again.set_visible(True)

            if ready():
                finish()
                return
            known = [0.0]
            bar.set_visible(True)
            state.set_label(_("Installing…"))

            def draw():
                if running[0]:
                    bar.set_fraction(known[0]) if known[0] else bar.pulse()
                return running[0]

            GLib.timeout_add(120, draw)
            background(lambda: work(lambda part: known.__setitem__(0, part)), finish, failed)

        step()

    def _play(self):
        self._hear.set_sensitive(False)
        greeting = _("Hello! I am ready. What shall we do?")
        say(self._voice(), greeting, lambda: self._hear.set_sensitive(True))

    def _show_trust(self, page, given):
        if given:
            self._trust_row.show(True, _("Permission given"))
        else:
            self._trust_row.show(False, str(checks.FOLDER).replace(str(Path.home()), "~", 1), _("Open the question"), self._ask_trust)
        page.forward.set_sensitive(given)

    def _ask_trust(self):
        if not checks.open_terminal(parts.REQUIREMENTS.parent / "bin/okaytux", "trust"):
            self._window.toast(_("No terminal was found. Run this in one: okaytux trust"))


def examples():
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    for text in ("“Open the file manager.”", "“Search for the weather in the browser.”",
                 "“Draw a circle in the drawing program.”"):
        box.append(Gtk.Label(label=_(text), wrap=True, justify=Gtk.Justification.CENTER, css_classes=["voice-example"]))
    return box
