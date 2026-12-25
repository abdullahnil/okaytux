"""The strip at the top of the window that offers a newer version, and the dialogs behind it."""
from gi.repository import Adw, Gio, GLib, Gtk

from . import VERSION, updates
from .text import _
from .widgets import background


class UpdateBanner:
    def __init__(self, window):
        self.widget = Adw.Banner(button_label=_("Update"))
        self._window = window
        self._version = None
        self._installed = False  # the newer one is there, but this process still runs the old one
        self.widget.connect("button-clicked", lambda _banner: self._offer())

    def check(self, now=False):
        """Now is when the user asked for it, who then also wants to hear that there is nothing."""
        if self._installed:
            self._window.toast(self.widget.get_title())
            return

        def checked(version):
            self._version = version
            if version:
                self.widget.set_title(_("OkayTux {version} is available").format(version=version))
            elif now:
                self._window.toast(_("OkayTux {version} is the newest version").format(version=VERSION))
            self.widget.set_revealed(bool(version))

        background(lambda: updates.check(now), checked,
                   lambda _error: now and self._window.toast(_("GitHub could not be asked for a newer version")))

    def _offer(self):
        packaged = updates.package() is not None
        dialog = Adw.AlertDialog(
            heading=_("OkayTux {version} is available").format(version=self._version),
            body=_("You have {version}. Your settings stay. The system asks for your password.").format(version=VERSION)
            if packaged else
            _("This copy was installed from the source code. Run “git pull” and “./install.sh” in its folder."))
        dialog.add_response("later", _("Later"))
        dialog.add_response("page", _("What is new"))
        if packaged:
            dialog.add_response("update", _("Update"))
            dialog.set_response_appearance("update", Adw.ResponseAppearance.SUGGESTED)
            dialog.set_default_response("update")

        def answered(_dialog, answer):
            if answer == "page":
                Gio.AppInfo.launch_default_for_uri(f"{updates.RELEASES}/tag/v{self._version}", None)
            elif answer == "update":
                self._install(self._version)

        dialog.connect("response", answered)
        dialog.present(self._window)

    def _install(self, version):
        bar = Gtk.ProgressBar()
        dialog = Adw.AlertDialog(heading=_("Updating OkayTux"), extra_child=bar, can_close=False)
        dialog.present(self._window)
        # The download has a length, the package manager's work has not.
        pulse = GLib.timeout_add(150, lambda: (bar.get_fraction() in (0, 1) and bar.pulse(), True)[1])

        def end(heading, body):
            GLib.source_remove(pulse)
            bar.set_visible(False)
            dialog.set_can_close(True)
            dialog.set_heading(heading)
            dialog.set_body(body)
            dialog.add_response("close", _("Close"))

        def installed(done):
            if not done:
                GLib.source_remove(pulse)
                dialog.force_close()
                return
            self._installed = True
            self.widget.set_title(_("Log out and in once to use OkayTux {version}").format(version=version))
            self.widget.set_button_label(None)
            end(_("OkayTux {version} is installed").format(version=version),
                _("Log out and in once, so that the penguin in the top bar is the new one too."))

        background(lambda: updates.install(version, lambda part: GLib.idle_add(lambda: bar.set_fraction(part))),
                   installed, lambda error: end(_("The update did not work"), str(error)))
