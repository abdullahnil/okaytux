import hashlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from okaytux import allowed, config, session, updates
from okaytux.assistant import Assistant, is_stop, step
from okaytux.ears import BEFORE, STARTS, Splitter
from okaytux.mouth import plain

RULE = "─" * 40


class Script:
    def __init__(self, *chances):
        self.chances = list(chances)

    def __call__(self, frame):
        return self.chances.pop(0) if self.chances else 0.0

    def reset(self):
        pass


class UpdateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for name, value in (("STATE", Path(folder.name, "new/update.json")), ("VERSION", "0.9.9")):
            patch = mock.patch.object(updates, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def test_compares_numbers_and_not_letters(self):
        self.assertTrue(updates.newer("0.9.10"))
        self.assertFalse(updates.newer("0.9.9"))
        self.assertFalse(updates.newer("0.8.12"))

    def test_asks_once_a_day_or_when_told_to(self):
        with mock.patch.object(updates, "latest", return_value="1.0.0") as latest:
            self.assertEqual([updates.check(), updates.check()], ["1.0.0", "1.0.0"])
            self.assertEqual(latest.call_count, 1)
            updates.check(now=True)
            self.assertEqual(latest.call_count, 2)
            with mock.patch.object(updates.time, "time", return_value=updates.time.time() + updates.EVERY + 1):
                updates.check()
            self.assertEqual(latest.call_count, 3)

    def test_is_silent_after_the_update_and_announces_once(self):
        with mock.patch.object(updates, "latest", return_value="1.0.0"):
            self.assertTrue(updates.check())
            self.assertEqual([updates.announce("1.0.0"), updates.announce("1.0.0")], [True, False])
            with mock.patch.object(updates, "VERSION", "1.0.0"):
                self.assertIsNone(updates.check())

    def test_survives_a_broken_file_and_no_network(self):
        updates.STATE.parent.mkdir()
        updates.STATE.write_text("[")
        with mock.patch.object(updates, "_open", side_effect=OSError("offline")), self.assertRaises(updates.Failed):
            updates.check()

    def test_believes_only_the_address_of_a_release(self):
        for address, version in ((f"{updates.RELEASES}/tag/v1.2.3", "1.2.3"), (f"{updates.RELEASES}/tag/v1.2.3/../x", None),
                                 ("https://example.org/tag/v1.2.3", None), (updates.RELEASES, None)):
            answer = mock.MagicMock()
            answer.__enter__.return_value.geturl.return_value = address
            with mock.patch.object(updates, "_open", return_value=answer):
                if version:
                    self.assertEqual(updates.latest(), version)
                else:
                    self.assertRaises(updates.Failed, updates.latest)

    def _install(self, content, code=0):
        """Installs a package with this content, where the release has the checksum of b"good"."""
        answer = mock.MagicMock()
        answer.__enter__.return_value.read.return_value = f"{hashlib.sha256(b'good').hexdigest()}  okaytux.rpm\n".encode()
        with mock.patch.object(updates, "package", return_value=("okaytux.rpm", ("dnf", "install", "-y"))), \
                mock.patch.object(updates, "_open", return_value=answer), \
                mock.patch("okaytux.parts.urllib.request.urlopen") as download, \
                mock.patch.object(updates.subprocess, "run", return_value=SimpleNamespace(returncode=code, stdout="why")) as run:
            download.return_value.__enter__.return_value = source = io.BytesIO(content)
            source.headers = {}
            try:
                return updates.install("1.0.0"), run
            except updates.Failed as error:
                return error, run

    def test_installs_only_what_the_release_lists(self):
        done, run = self._install(b"good")
        self.assertIs(done, True)
        self.assertEqual(run.call_args[0][0][:4], ["pkexec", "dnf", "install", "-y"])
        done, run = self._install(b"bad")
        self.assertIsInstance(done, updates.Failed)
        run.assert_not_called()

    def test_tells_a_refused_password_from_a_failure(self):
        self.assertIs(self._install(b"good", updates.REFUSED)[0], False)
        self.assertEqual(str(self._install(b"good", 1)[0]), "why")


class AllowedTest(unittest.TestCase):
    def test_changes_the_list_skytux_reads(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": folder}):
            self.assertEqual(allowed.load(), set())
            allowed.change(allow={"org.gnome.ptyxis", "*"})
            allowed.change(allow={"brave-browser"}, forget={"*", "never-there"})
            self.assertEqual(allowed.load(), {"org.gnome.ptyxis", "brave-browser"})
            self.assertEqual((Path(folder) / "skytux/allowed").stat().st_mode & 0o777, 0o600)

    def test_claude_cannot_reach_the_window_that_gives_permissions(self):
        self.assertEqual(allowed.tier("io.github.abdullahnil.OkayTux"), "never")

    def test_tells_what_is_risky_about_an_application(self):
        self.assertEqual([allowed.kind(each) for each in ("System;TerminalEmulator;", "FileManager;", "TextEditor;IDE;", None)],
                         ["terminal", "files", "code", "system"])


class SplitterTest(unittest.TestCase):
    def feed(self, chances, pause=0.1):
        splitter = Splitter(Script(*chances), pause)
        return [splitter.feed(bytes([n])) for n in range(len(chances))]

    def test_passes_on_only_speech_and_what_came_just_before(self):
        results = self.feed([0] * 40 + [0.9] * 10 + [0] * 10)
        passed = b"".join(b"".join(frames) for _, frames in results)
        self.assertEqual([event for event, _ in results if event], ["start", "end"])
        self.assertEqual(passed[0], 40 - BEFORE)
        self.assertEqual(passed, bytes(range(passed[0], 53)))

    def test_ignores_a_click(self):
        results = self.feed([0.9] * (STARTS - 1) + [0] * 20)
        self.assertFalse(any(event or frames for event, frames in results))

    def test_a_short_pause_does_not_end_a_sentence(self):
        results = self.feed([0.9] * 10 + [0, 0] + [0.9] * 10)
        self.assertEqual([event for event, _ in results if event], ["start"])


class SessionTest(unittest.TestCase):
    def arguments(self, **settings):
        with mock.patch.object(session, "find_claude", return_value="claude"):
            return session.command({**config.DEFAULTS, "language": "tr", **settings}, "/run/hooks", "id")

    def test_only_skytux_can_be_used(self):
        arguments = self.arguments(skytux="/src/skytux")
        value = lambda name: arguments[arguments.index(name) + 1]
        self.assertEqual(value("--tools"), "")
        self.assertEqual(value("--setting-sources"), "")
        self.assertEqual(value("--allowedTools"), "mcp__skytux")
        self.assertEqual(value("--permission-mode"), "dontAsk")
        self.assertIn("--strict-mcp-config", arguments)
        self.assertIn("--no-chrome", arguments)
        self.assertEqual(list(json.loads(value("--mcp-config"))["mcpServers"]), ["skytux"])

    def test_starts_the_included_skytux_unless_another_is_chosen(self):
        def folder(**settings):
            arguments = self.arguments(**settings)
            return json.loads(arguments[arguments.index("--mcp-config") + 1])["mcpServers"]["skytux"]["env"]["PYTHONPATH"]

        self.assertEqual(folder(), str(config.INCLUDED))
        self.assertTrue((config.INCLUDED / "skytux/__main__.py").is_file())
        self.assertEqual(folder(skytux="/src/skytux"), "/src/skytux")

    def test_reads_the_prompt(self):
        self.assertEqual(session.prompt(["❯ eski", RULE, "❯ dur█", RULE, "  mode"]), "dur")
        self.assertEqual(session.prompt([RULE, "❯ uzun bir", "  cümle", RULE]), "uzun bir cümle")
        self.assertEqual(session.prompt([RULE, '❯ Try "fix typecheck errors"', RULE]), "")
        self.assertEqual(session.prompt([RULE, "❯ ▁", RULE]), "")
        self.assertEqual(session.prompt([]), "")


class TextTest(unittest.TestCase):
    def test_stop_words(self):
        for text in ("Dur.", "İptal", "iptal et!", "STOP"):
            self.assertTrue(is_stop(text), text)
        self.assertFalse(is_stop("Durumu göster"))

    def test_speaks_plain_text(self):
        self.assertEqual(plain("## Oldu\n- **Bir** [bağlantı](https://a.b)\n```\nx = 1\n```\nson 🎉"), "Oldu Bir bağlantı son")


class StepTest(unittest.TestCase):
    def test_tells_what_a_call_does(self):
        self.assertEqual(step("mcp__skytux__open", {"app": "Firefox"}), {"name": "open", "app": "Firefox"})
        self.assertEqual(step("mcp__skytux__screenshot", {}), {"name": "look"})
        steps = [{"do": "key", "key": "ctrl+l"}, {"do": "click", "x": 1, "y": 1}, {"do": "wait"}]
        self.assertEqual(step("mcp__skytux__act", {"steps": steps}), {"name": "click", "mouse": "click"})
        self.assertEqual(step("mcp__skytux__act", {"steps": [{"do": "type", "text": "a"}]}), {"name": "type", "mouse": None})
        self.assertEqual(step("mcp__skytux__act", {"steps": "nonsense"})["name"], "look")


class SilentTest(unittest.TestCase):
    def assistant(self, speak, able=True):
        self.said, self.reports = [], []
        assistant = Assistant({**config.DEFAULTS, "speak": speak, "language": "tr"}, self.reports.append)
        self.addCleanup(assistant._folder.cleanup)
        assistant._ears = SimpleNamespace(mute=lambda muted: None)
        assistant._mouth = SimpleNamespace(able=able, say=self.said.append)
        assistant._on_hook({"hook_event_name": "Stop", "last_assistant_message": "Oldu."})
        if self.reports[-1]["state"] == "speaking":
            assistant.events.get(timeout=2)
        return self.reports[-1]

    def test_reads_out(self):
        self.assertEqual(self.assistant(True), {"state": "speaking", "said": "Oldu."})
        self.assertEqual(self.said, ["Oldu."])

    def test_shows_text_in_silent_mode_or_without_a_voice(self):
        for speak, able in ((False, True), (True, False)):
            self.assertEqual(self.assistant(speak, able), {"state": "listening", "said": "Oldu.", "silent": True})
            self.assertEqual(self.said, [])


if __name__ == "__main__":
    unittest.main()
