"""The application: the setup assistant at first, then a page to talk on and one with the settings."""
import json

from . import VERSION, checks, config, parts, text  # noqa: F401
from .widgets import (APP, LanguageRow, MicrophoneRows, SilentRow, background, button, load_css)
from .permissions import Permissions
from .update_banner import UpdateBanner
from .wizard import Wizard, complete, examples

from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

from .text import _
from .voices import VOICES

SKYTUX = "https://github.com/Yusuf-Yonturk/skytux"
PANEL = ("org.gnome.Shell", "/io/github/abdullahnil/OkayTux", "io.github.abdullahnil.OkayTux")

STATES = {
    "off": ("audio-input-microphone-symbolic", "Off", "Click to talk"),
    "starting": ("content-loading-symbolic", "Starting…", ""),
    "listening": ("audio-input-microphone-symbolic", "Listening", "Just speak"),
    "hearing": ("audio-input-microphone-symbolic", "Hearing you", ""),
    "thinking": ("content-loading-symbolic", "Working", "Say “stop” to interrupt"),
    "speaking": ("audio-volume-high-symbolic", "Speaking", "Click to end"),
}

PLACES = (("far-left", "Far left"), ("left", "Left"), ("right", "Right"), ("far-right", "Far right"))
MODELS = (("haiku", "Haiku: fastest"), ("sonnet", "Sonnet: balanced"), ("opus", "Opus: smartest"))


def ask_panel(method, arguments, done, failed):
    """Asks the button in the panel, which may not be there."""
    def finished(bus, result):
        try:
            answer = bus.call_finish(result).unpack()
        except GLib.Error:
            failed()
        else:
            done(*answer)

    Gio.bus_get_sync(Gio.BusType.SESSION).call(*PANEL, method, arguments, None, Gio.DBusCallFlags.NONE, 3000, None, finished)


def keys(shortcut):
    """'<Control><Alt>o' as 'Ctrl+Alt+O'"""
    _valid, key, modifiers = Gtk.accelerator_parse(shortcut)
    return Gtk.accelerator_get_label(key, modifiers)


class TalkPage(Gtk.Box):
    """Shows what the button in the panel does. The panel runs the assistant; this page only asks it to."""

    def __init__(self, window):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self._window = window
        self._bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        self._count = -1
        self._banner = Adw.Banner()
        self._banner.connect("button-clicked", lambda _banner: self._repair())
        self.append(self._banner)

        self._icon = Gtk.Image()
        self._talk = Gtk.Button(child=self._icon, css_classes=["circular", "voice-talk"])
        self._talk.connect("clicked", lambda _button: self._toggle())
        self._halo = Gtk.Box(halign=Gtk.Align.CENTER, css_classes=["voice-halo"], margin_top=18)
        self._halo.append(self._talk)
        self._title = Gtk.Label(css_classes=["title-2"], margin_top=6)
        self._hint = Gtk.Label(css_classes=["dim-label"], margin_bottom=12)
        for widget in (self._halo, self._title, self._hint):
            self.append(widget)

        self._messages = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin_top=6, margin_bottom=18,
                                 margin_start=18, margin_end=18, valign=Gtk.Align.END)
        self._scroller = Gtk.ScrolledWindow(vexpand=True, hscrollbar_policy=Gtk.PolicyType.NEVER,
                                            child=Adw.Clamp(maximum_size=560, child=self._messages))
        empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, valign=Gtk.Align.CENTER, margin_start=18,
                        margin_end=18, margin_bottom=24)
        empty.append(Gtk.Label(label=_("Things to try"), css_classes=["heading", "dim-label"]))
        empty.append(examples())
        self._stack = Gtk.Stack(vexpand=True, transition_type=Gtk.StackTransitionType.CROSSFADE)
        self._stack.add_named(empty, "empty")
        self._stack.add_named(self._scroller, "messages")
        self.append(self._stack)
        # New messages are at the end.
        adjustment = self._scroller.get_vadjustment()
        adjustment.connect("changed", lambda _a: adjustment.set_value(adjustment.get_upper()))

        self._bus.signal_subscribe(PANEL[0], PANEL[2], "Changed", PANEL[1], None, Gio.DBusSignalFlags.NONE,
                                   lambda *args: self._show(json.loads(args[5].unpack()[0])))
        self._show({"state": "off", "messages": []})
        self.refresh()

    def refresh(self):
        def there(status):
            self._banner.set_revealed(False)
            self._talk.set_sensitive(True)
            self._show(json.loads(status))

        def missing():
            self._talk.set_sensitive(False)
            off = checks.extension_state(checks.OURS) == "off"
            self._banner.set_title(_("The button in the top bar is switched off.") if off else
                                   _("GNOME has not loaded the button yet. Log out and in once."))
            self._banner.set_button_label(_("Switch on") if off else None)
            self._banner.set_revealed(True)

        ask_panel("Status", None, there, missing)

    def _repair(self):
        checks.enable_extension(checks.OURS)
        GLib.timeout_add(700, lambda: self.refresh() and False)

    def _toggle(self):
        ask_panel("Toggle", None, lambda *_answer: None, self.refresh)

    def _show(self, status):
        state = status["state"] if status["state"] in STATES else "off"
        icon, title, hint = STATES[state]
        self._icon.set_from_icon_name(icon)
        self._title.set_label(_(title))
        words = _(hint) if hint else ""
        if state == "off" and status.get("shortcut"):
            words = _("Click to talk, or press {keys}").format(keys=keys(status["shortcut"]))
        self._hint.set_label(words)
        self._talk.set_css_classes(["circular", "voice-talk", *(["on"] if state != "off" else [])])
        self._talk.set_tooltip_text(_("Click to talk") if state == "off" else _("Click to end"))
        self._halo.set_css_classes(["voice-halo", state])
        messages = status["messages"]
        if len(messages) == self._count and state != "off":
            return
        self._count = len(messages)
        while child := self._messages.get_first_child():
            self._messages.remove(child)
        for who, words in messages:
            label = Gtk.Label(label=words, wrap=True, selectable=True, xalign=0, natural_wrap_mode=Gtk.NaturalWrapMode.WORD,
                              halign=Gtk.Align.END if who == "you" else Gtk.Align.START, max_width_chars=46,
                              css_classes=["voice-bubble", *({"you": ["mine"], "error": ["problem"]}.get(who, []))])
            self._messages.append(label)
        self._stack.set_visible_child_name("messages" if messages else "empty")


class ShortcutRow(Adw.ActionRow):
    """Shows the keys that switch the listening on and off, and asks for others."""

    def __init__(self, window, shortcut, changed):
        super().__init__(title=_("Keyboard shortcut"), activatable=True)
        self._window = window
        self._shortcut = shortcut
        self._changed = changed
        self._asking = False
        self._label = Adw.ShortcutLabel(disabled_text=_("None"), valign=Gtk.Align.CENTER)
        self.add_suffix(self._label)
        self.add_suffix(Gtk.Image(icon_name="go-next-symbolic"))
        self.connect("activated", lambda _row: self._ask())
        self.connect("map", lambda _row: self._show())

    def _show(self):
        self._label.set_accelerator(self._shortcut)
        self.set_subtitle(_("Starts and stops the listening from anywhere"))

        def there(status):
            if self._shortcut and not json.loads(status).get("shortcut"):
                self.set_subtitle(_("Something else uses these keys. Choose others"))

        ask_panel("Status", None, there, lambda: None)

    def _set(self, shortcut, done):
        # Without the button nothing can tell whether the keys are free; it tries them when it is loaded.
        ask_panel("SetShortcut", GLib.Variant("(s)", (shortcut,)), done, lambda: done(True))

    def _ask(self):
        if self._asking:  # a double click
            return
        self._asking = True
        dialog = Adw.AlertDialog(heading=_("Press the new shortcut"),
                                 body=_("Ctrl, Alt or Super together with another key. Backspace switches it off."))
        dialog.add_response("cancel", _("Cancel"))
        chosen = [self._shortcut]

        def pressed(_controller, key, code, state):
            modifiers = state & Gtk.accelerator_get_default_mod_mask()
            if key == Gdk.KEY_BackSpace and not modifiers:
                chosen[0] = ""
            elif key == Gdk.KEY_Escape and not modifiers:
                return False  # closes the dialog
            else:
                # The key without Shift: GNOME wants <Shift>2, not <Shift>quotedbl.
                found, plain, *_rest = dialog.get_display().translate_key(code, Gdk.ModifierType(0), controller.get_group())
                key = plain if found else key
                strong = modifiers & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.ALT_MASK | Gdk.ModifierType.SUPER_MASK)
                if not Gtk.accelerator_valid(key, modifiers) or not (strong or Gdk.KEY_F1 <= key <= Gdk.KEY_F35):
                    return bool(strong)
                chosen[0] = Gtk.accelerator_name(key, modifiers)
            dialog.close()
            return True

        def closed(_dialog):
            self._asking = False
            wanted = chosen[0]

            def tried(free):
                if free:
                    self._shortcut = wanted
                    self._changed(wanted)
                    self._show()
                else:
                    self._window.toast(_("Something else uses {keys}").format(keys=keys(wanted)))
                    self._set(self._shortcut, lambda _free: self._show())

            self._set(wanted, tried)

        controller = Gtk.EventControllerKey(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        controller.connect("key-pressed", pressed)
        dialog.add_controller(controller)
        dialog.connect("closed", closed)
        # The old keys would start the assistant instead of arriving here.
        self._set("", lambda _free: dialog.present(self._window))


class SettingsPage(Adw.PreferencesPage):
    def __init__(self, window):
        super().__init__()
        self._window = window
        settings = window.settings

        speech = Adw.PreferencesGroup(title=_("Speech"), description=_("Language, microphone and pause change the next time you switch it on."))
        self._silent = SilentRow(settings["language"], not settings["speak"], lambda active: self._voice(speak=not active))
        speech.add(LanguageRow(settings["language"], lambda code: self._voice(language=code)))
        speech.add(self._silent.row)
        self._captions = Adw.SwitchRow(title=_("Show the text too"),
                                       subtitle=_("What you said, what Claude is doing and its reply, next to the pointer"))
        self._captions.connect("notify::active", lambda *_args: self._captions.get_sensitive()
                               and self._save(captions=self._captions.get_active()))
        self._show_captions()
        speech.add(self._captions)
        rows = MicrophoneRows(settings["microphone"], lambda name: self._save(microphone=name))
        speech.add(rows.choice)
        speech.add(rows.test)
        speech.add(self._number("pause", _("Pause that ends a sentence"),
                                _("Seconds. Longer if you are cut off, shorter for quicker answers"), 0.4, 3, 0.1, 1))
        speech.add(ShortcutRow(window, settings["shortcut"], lambda shortcut: self._save(shortcut=shortcut)))
        self.add(speech)

        panel = Adw.PreferencesGroup(title=_("Top bar"))
        places = [name for name, _label in PLACES]
        place = Adw.ComboRow(title=_("Place of the penguin"), model=Gtk.StringList.new([_(label) for _name, label in PLACES]))
        place.set_selected(places.index(settings["position"]) if settings["position"] in places else 2)
        place.connect("notify::selected", lambda *_args: self._save(position=places[place.get_selected()]))
        panel.add(place)
        self.add(panel)

        claude = Adw.PreferencesGroup(
            title="Claude", description=_("Larger models are smarter, slower and use more of your limit."))
        names = [name for name, _label in MODELS]
        labels = [_(label) for _name, label in MODELS]
        if settings["model"] not in names:  # set by hand in the file
            names.append(settings["model"])
            labels.append(settings["model"])
        model = Adw.ComboRow(title=_("Model"), model=Gtk.StringList.new(labels))
        model.set_selected(names.index(settings["model"]))
        model.connect("notify::selected", lambda *_args: self._save(model=names[model.get_selected()]))
        claude.add(model)
        claude.add(self._number("idle_minutes", _("Switch off by itself"), _("Minutes without speech; 0 means never"),
                                0, 120, 1, 0))
        self.add(claude)

        for group in Permissions(window, everything=True).groups:
            self.add(group)

        updates = Adw.PreferencesGroup(title=_("Updates"))
        daily = Adw.SwitchRow(title=_("Look for updates"), subtitle=_("Asks GitHub once a day. Nothing is installed without you"),
                              active=settings["updates"])
        daily.connect("notify::active", lambda *_args: self._save(updates=daily.get_active()))
        updates.add(daily)
        look = Adw.ActionRow(title=_("This is OkayTux {version}").format(version=VERSION))
        look.add_suffix(button(_("Look now"), lambda: window.updates.check(now=True)))
        updates.add(look)
        self.add(updates)

        setup = Adw.PreferencesGroup(title=_("Setup"))
        again = Adw.ButtonRow(title=_("Run the setup assistant again"), end_icon_name="go-next-symbolic")
        again.connect("activated", lambda _row: window.show_wizard())
        setup.add(again)
        self.add(setup)
        Gio.bus_get_sync(Gio.BusType.SESSION).signal_subscribe(
            PANEL[0], PANEL[2], "Changed", PANEL[1], None, Gio.DBusSignalFlags.NONE,
            lambda *args: self._switched(json.loads(args[5].unpack()[0]).get("silent", False)))

    def _number(self, key, title, subtitle, lowest, highest, step, digits):
        row = Adw.SpinRow.new_with_range(lowest, highest, step)
        row.set_title(title)
        row.set_subtitle(subtitle)
        row.set_digits(digits)
        row.set_value(self._window.settings[key])
        row.connect("notify::value", lambda *_args: self._save(**{key: round(row.get_value(), digits) if digits
                                                                  else int(row.get_value())}))
        return row

    def _show_captions(self):
        """Without a voice the text is all there is, so it cannot be switched off."""
        settings = self._window.settings
        choice = settings["speak"] and VOICES.get(settings["language"]) is not None
        self._captions.set_sensitive(False)  # so that this change is not saved
        self._captions.set_active(settings["captions"] or not choice)
        self._captions.set_sensitive(choice)

    def _switched(self, silent):
        """The panel's menu has the silent mode too."""
        if silent == self._window.settings["speak"]:
            self._window.settings = config.load()
            self._silent.show(not self._window.settings["speak"])
            self._show_captions()

    def _save(self, **changes):
        self._window.settings = config.save(changes)
        ask_panel("Reload", None, lambda: None, lambda: None)

    def _voice(self, **changes):
        self._save(**changes)
        settings = self._window.settings
        self._silent.show_language(settings["language"])
        self._show_captions()
        voice = VOICES.get(settings["language"]) if settings["speak"] else None
        if not parts.voice_ready(voice):
            toast = self._window.toast(f"{voice.name}: {_('Installing…')}", 0)
            background(lambda: parts.install_voice(voice),
                       lambda _result: (toast.dismiss(), self._window.toast(f"{voice.name}: {_('Ready')}")),
                       lambda _error: (toast.dismiss(), self._window.toast(_("The voice could not be downloaded"))))


class Window(Adw.ApplicationWindow):
    def __init__(self, app, setup):
        super().__init__(application=app, title="OkayTux", default_width=560, default_height=720,
                         width_request=360, height_request=480)
        self.settings = config.load()
        text.use(self.settings["language"])
        self._toasts = Adw.ToastOverlay()
        self.set_content(self._toasts)
        self._talk = None
        if setup or not complete(self.settings):
            self.show_wizard()
        else:
            self._show_main()
        self.connect("notify::is-active", lambda *_args: self._talk and self._talk.refresh())

    def toast(self, words, seconds=5):
        toast = Adw.Toast(title=words, timeout=seconds)
        self._toasts.add_toast(toast)
        return toast

    def show_wizard(self):
        self._talk = None
        self._toasts.set_child(Wizard(self, self._show_main))

    def _show_main(self):
        self.settings = config.load()
        text.use(self.settings["language"])
        ask_panel("Reload", None, lambda: None, lambda: None)
        self._talk = TalkPage(self)
        stack = Adw.ViewStack()
        stack.add_titled_with_icon(self._talk, "talk", _("Talk"), "audio-input-microphone-symbolic")
        stack.add_titled_with_icon(SettingsPage(self), "settings", _("Settings"), "emblem-system-symbolic")
        header = Adw.HeaderBar(title_widget=Adw.ViewSwitcher(stack=stack, policy=Adw.ViewSwitcherPolicy.WIDE))
        about = Gtk.Button(icon_name="help-about-symbolic", tooltip_text=_("About OkayTux"))
        about.connect("clicked", lambda _button: self._about())
        header.pack_end(about)
        view = Adw.ToolbarView(content=stack)
        view.add_top_bar(header)
        self.updates = UpdateBanner(self)
        view.add_top_bar(self.updates.widget)
        if self.settings["updates"]:
            self.updates.check()
        self._toasts.set_child(view)

    def _about(self):
        about = Adw.AboutDialog(application_name="OkayTux", application_icon=APP, version=VERSION,
                                developer_name="abdullahnil", license_type=Gtk.License.GPL_3_0, comments="\n\n".join((
                                    _("Talk with Claude Code about your desktop"),
                                    _("OkayTux sees and uses your windows through SkyTux, a project by Yusuf Yontürk. "
                                      "It includes a copy with small changes."),
                                    _("OkayTux is independent. The author of SkyTux and Anthropic are not responsible for it."))))
        about.add_link(_("SkyTux on GitHub"), SKYTUX)
        about.add_credit_section(_("Seeing and using windows: SkyTux"),
                                 [f"Yusuf Yontürk {SKYTUX}", f"{_('Contributors')} {SKYTUX}/graphs/contributors"])
        about.add_credit_section(_("Hearing and speaking"),
                                 ["Silero VAD https://github.com/snakers4/silero-vad", "Piper https://github.com/OHF-Voice/piper1-gpl"])
        about.add_legal_section("SkyTux", "© Yusuf Yontürk", Gtk.License.GPL_3_0, None)
        about.present(self)


def main(setup=False):
    app = Adw.Application(application_id=APP, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)

    def run(_app, line):
        window = app.get_active_window()
        wants_setup = "--setup" in line.get_arguments()
        if window is None:
            load_css()
            window = Window(app, wants_setup)
        elif wants_setup:
            window.show_wizard()
        window.present()
        return 0

    app.connect("command-line", run)
    return app.run(["okaytux", *(["--setup"] if setup else [])])
