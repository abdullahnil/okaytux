"""What Claude may use without a question, in the setup assistant and in the settings."""
from gi.repository import Adw, Gtk

from . import allowed
from .text import _
from .widgets import button

RISKS = (
    ("terminal", "utilities-terminal-symbolic", "Terminals",
     "Runs any command as you",
     "In {app}, Claude can run any command as you. It could delete all your files, install programs, or send your "
     "passwords and private files to someone."),
    ("files", "folder-symbolic", "File managers",
     "Can delete all your files and start programs",
     "In {app}, Claude can open, move and delete all your files, and start programs."),
    ("code", "text-editor-symbolic", "Code editors",
     "Have a terminal inside, so they can do all that a terminal can",
     "{app} can run code and commands as you. Claude could delete all your files, install programs, or send your "
     "passwords and private files to someone."),
    ("system", "emblem-system-symbolic", "System settings and tools",
     "Can break the system or lock you out",
     "In {app}, Claude can change how your computer works. It could remove programs, switch off protection, erase a disk "
     "or lock you out."),
)


class Permissions:
    """Groups of rows that show and change SkyTux's list. `everything` adds the ordinary applications in it."""

    def __init__(self, window, everything=False):
        self._window = window
        self._showing = False
        self._apps = allowed.installed()
        self._others = []

        self._ordinary = Adw.SwitchRow(
            title=_("Do not ask about ordinary applications"), title_lines=0, subtitle_lines=0,
            subtitle=_("Browser, music, office and so on. Claude can do there whatever you can, also on websites where you "
                       "are signed in"))
        self._ordinary.connect("notify::active", lambda *_args: self._switch(
            self._ordinary, {allowed.EVERYTHING}, self._ordinary.get_active()))
        # SkyTux's own window changes the list too.
        self._ordinary.connect("map", lambda _row: self.refresh())
        first = Adw.PreferencesGroup()
        first.add(self._ordinary)

        risky = Adw.PreferencesGroup(title=_("Dangerous applications"), description=_(
            "Best left off: SkyTux then asks when one is needed, and you see what for. If you allow one here, a "
            "misunderstanding, a voice from a video or a text on a web page can be enough to do lasting damage."))
        self._risky = []
        self._counts = []
        for kind, icon, title, short, warning in RISKS:
            apps = [app for app in self._apps if app.kind == kind]
            if not apps:
                continue
            row = Adw.ExpanderRow(title=_(title), subtitle=_(short), subtitle_lines=0)
            row.add_prefix(Gtk.Image(icon_name=icon))
            count = Gtk.Label(css_classes=["warning"])
            row.add_suffix(count)
            self._counts.append((count, apps))
            for app in apps:
                each = Adw.SwitchRow(title=app.title, use_markup=False)
                each.connect("notify::active", self._switch_risky, app, warning)
                row.add_row(each)
                self._risky.append((each, app))
            risky.add(row)

        self.groups = [first, risky]
        self._more = None
        if everything:
            first.set_title(_("Permissions"))
            first.set_description(_("SkyTux in Claude Code uses the same list. It asks again about what you take back the "
                                    "next time it starts."))
            self._more = Adw.PreferencesGroup(title=_("Other allowed applications"))
            self.groups.append(self._more)
        self.refresh()

    def refresh(self):
        names = allowed.load()
        self._showing = True
        self._ordinary.set_active(allowed.EVERYTHING in names)
        for row, app in self._risky:
            row.set_active(bool(app.names & names))
        self._showing = False
        for label, apps in self._counts:
            number = sum(bool(app.names & names) for app in apps)
            label.set_label(_("{n} allowed").format(n=number) if number else "")
        if self._more:
            self._list(names - {allowed.EVERYTHING} - {name for _row, app in self._risky for name in app.names})

    def _list(self, names):
        for row in self._others:
            self._more.remove(row)
        self._others = []
        self._more.set_visible(bool(names))
        while names:
            name = min(names)
            app = next((app for app in self._apps if name in app.names), None)
            same = {name} | (app.names if app else set())
            names = names - same
            row = Adw.ActionRow(title=app.title if app else name, use_markup=False)
            row.add_suffix(button(_("Take back"), lambda same=same: self._change(forget=same)))
            self._more.add(row)
            self._others.append(row)

    def _change(self, **changes):
        try:
            allowed.change(**changes)
        except OSError as error:
            self._window.toast(str(error))
        self.refresh()

    def _switch(self, _row, names, on):
        if not self._showing:
            self._change(**{"allow" if on else "forget": names})

    def _switch_risky(self, row, _property, app, warning):
        if self._showing or not row.get_active():
            self._switch(row, app.names, False)
            return
        self.refresh()  # it stays off until the warning has been answered
        dialog = Adw.AlertDialog(heading=_("Allow {app} for good?").format(app=app.title), body="\n\n".join((
            _(warning).format(app=app.title),
            _("SkyTux will not ask about it again, and there is no undo for what Claude does there."))))
        dialog.add_response("cancel", _("Keep asking"))
        dialog.add_response("allow", _("Allow anyway"))
        dialog.set_response_appearance("allow", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")
        dialog.connect("response", lambda _dialog, answer: answer == "allow" and self._change(allow=app.names))
        dialog.present(self._window)
