"""Pieces that the setup assistant and the main window share."""
import array
import math
import subprocess
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from . import checks, parts  # noqa: E402
from .text import _  # noqa: E402
from .voices import LANGUAGES, VOICES  # noqa: E402

APP = "io.github.abdullahnil.OkayTux"

CSS = """
.voice-talk { min-width: 132px; min-height: 132px; padding: 0; transition: 200ms; }
.voice-talk image { -gtk-icon-size: 52px; }
.voice-talk.on { background-color: @accent_bg_color; color: @accent_fg_color; }
.voice-halo { border-radius: 9999px; padding: 14px; transition: 300ms; }
.voice-halo.listening { background-color: alpha(@accent_bg_color, 0.14); }
.voice-halo.hearing { background-color: alpha(@accent_bg_color, 0.38); }
.voice-halo.speaking { background-color: alpha(@accent_bg_color, 0.22); }
.voice-bubble { padding: 9px 14px; border-radius: 16px; background-color: alpha(currentColor, 0.09); }
.voice-bubble.mine { background-color: @accent_bg_color; color: @accent_fg_color; }
.voice-bubble.problem { background-color: alpha(@error_bg_color, 0.2); }
.voice-example { font-size: 1.05em; }
"""


def load_css():
    provider = Gtk.CssProvider()
    provider.load_from_string(CSS)
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider,
                                              Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)


def background(work, done, failed=None):
    """Runs work() in a thread and hands its result to done(), or its exception to failed(), in the main loop."""
    def run():
        try:
            result = work()
        except Exception as error:  # shown to the user, whatever it is
            if failed is None:
                raise
            GLib.idle_add(lambda error=error: failed(error) and False)  # Python forgets the name after the block
        else:
            GLib.idle_add(lambda: done(result) and False)

    threading.Thread(target=run, daemon=True).start()


def button(label, action, *classes):
    widget = Gtk.Button(label=label, valign=Gtk.Align.CENTER, css_classes=list(classes))
    widget.connect("clicked", lambda _button: action())
    return widget


class LanguageRow(Adw.ComboRow):
    def __init__(self, language, changed):
        self._codes = list(LANGUAGES)
        super().__init__(title=_("Language"), model=Gtk.StringList.new(list(LANGUAGES.values())), enable_search=True,
                         expression=Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))
        self.set_selected(self._codes.index(language))
        self.connect("notify::selected", lambda *_args: changed(self._codes[self.get_selected()]))


class SilentRow:
    """Replies as text on the screen instead of a voice. That is all there is for a language without one."""

    def __init__(self, language, silent, changed):
        self.row = Adw.SwitchRow(title=_("Silent mode"))
        self._silent = silent
        self._changed = changed
        self.show_language(language)
        self.row.connect("notify::active", lambda *_args: self._switched())

    def _switched(self):
        if self.row.get_sensitive() and self.row.get_active() != self._silent:
            self._silent = self.row.get_active()
            self._describe()
            self._changed(self._silent)

    def show(self, silent):
        """Switched somewhere else, such as in the panel."""
        self._silent = silent
        self.show_language(self._language)

    def show_language(self, language):
        self._language = language
        voice = VOICES.get(language)
        self.row.set_sensitive(voice is not None)
        self.row.set_active(self._silent or voice is None)
        self._describe()

    def _describe(self):
        voice = VOICES.get(self._language)
        if voice is None:
            self.row.set_subtitle(_("There is no free voice for this language yet, so replies appear on the screen"))
        elif self._silent:
            self.row.set_subtitle(_("Replies appear as text on the screen"))
        else:
            licence = voice.licence + (f" ({_('not for commercial use')})" if "NC" in voice.licence else "")
            name = voice.name.split("-")[1].replace("_", " ").title()
            self.row.set_subtitle(_("Voice: {name} · licence {licence}").format(name=name, licence=licence))


class MicrophoneRows:
    """A row to choose the microphone and one that shows whether it hears anything."""

    def __init__(self, chosen, changed):
        self._names = [""]
        self._process = None
        self._level = 0.0
        labels = [_("Default")]
        for name, description in checks.microphones():
            self._names.append(name)
            labels.append(description)
        if chosen not in self._names:  # unplugged at the moment
            self._names.append(chosen)
            labels.append(chosen)
        self.choice = Adw.ComboRow(title=_("Microphone"), model=Gtk.StringList.new(labels))
        self.choice.set_selected(self._names.index(chosen))
        self.choice.connect("notify::selected", lambda *_args: (self.stop(), changed(self.name)))
        self.test = Adw.ActionRow(title=_("Test the microphone"), subtitle=_("Nothing is recorded or sent"))
        self._bar = Gtk.LevelBar(min_value=0, max_value=1, width_request=120, valign=Gtk.Align.CENTER)
        for offset in ("low", "high", "full"):
            self._bar.remove_offset_value(offset)
        self._button = button(_("Test"), self._toggle)
        self.test.add_suffix(self._bar)
        self.test.add_suffix(self._button)
        self.test.connect("unmap", lambda _row: self.stop())

    @property
    def name(self):
        return self._names[self.choice.get_selected()]

    def _toggle(self):
        if self._process:
            self.stop()
            return
        target = ["--target", self.name] if self.name else []
        self._process = process = subprocess.Popen(
            ["pw-record", "--raw", "--format", "s16", "--rate", "16000", "--channels", "1", "--latency", "64ms", *target, "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self._button.set_label(_("Stop"))

        def listen():
            while len(data := process.stdout.read(2048)) == 2048:
                samples = array.array("h", data)
                loudness = math.sqrt(sum(value * value for value in samples) / len(samples)) / 32768
                # From -60 dB, a silent room, to -15 dB, a loud voice.
                self._level = min(1, max(0, (20 * math.log10(loudness or 1e-6) + 60) / 45))

        def draw():
            if self._process is not process:
                return False
            self._bar.set_value(max(self._level, self._bar.get_value() * 0.8))
            return True

        threading.Thread(target=listen, daemon=True).start()
        GLib.timeout_add(50, draw)

    def stop(self):
        if self._process:
            self._process.terminate()
            self._process = None
            self._bar.set_value(0)
            self._button.set_label(_("Test"))


def say(voice, text, done):
    """Reads a sentence out with the installed voice."""
    code = ("import sys; from okaytux.mouth import Mouth; Mouth(sys.argv[1]).say(sys.argv[2])")
    root = str(parts.REQUIREMENTS.parent)
    background(lambda: subprocess.run([str(parts.PYTHON), "-B", "-c", code, voice.name, text], cwd=root,
                                      stderr=subprocess.DEVNULL, timeout=60), lambda _result: done(), lambda _error: done())
