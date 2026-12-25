import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';

const PROGRAM = GLib.build_filenamev([GLib.get_user_data_dir(), 'skytux-voice', 'venv', 'bin', 'skytux-voice']);
const PATIENCE = 8; // seconds the program has to end by itself
const TURKISH = GLib.get_language_names()[0].startsWith('tr');
const tr = (english, turkish) => TURKISH ? turkish : english;

const STATES = {
    off: ['microphone-disabled-symbolic', tr('Off. Click to talk.', 'Kapalı. Konuşmak için tıkla.')],
    starting: ['content-loading-symbolic', tr('Starting…', 'Başlıyor…')],
    listening: ['audio-input-microphone-symbolic', tr('Listening', 'Dinliyor')],
    hearing: ['audio-input-microphone-symbolic', tr('Hearing you', 'Seni duyuyor')],
    thinking: ['content-loading-symbolic', tr('Working', 'Çalışıyor')],
    speaking: ['audio-volume-high-symbolic', tr('Speaking', 'Konuşuyor')],
};

export default class SkyTuxVoiceExtension extends Extension {
    enable() {
        this._button = new PanelMenu.Button(0.5, 'SkyTux Voice');
        this._icon = new St.Icon({style_class: 'system-status-icon'});
        this._button.add_child(this._icon);

        // The left button switches on and off, the right one opens the menu.
        this._button._clickGesture.set_enabled(false);
        const click = new Clutter.ClickGesture();
        click.connect('recognize', () => {
            if (click.get_button() === Clutter.BUTTON_SECONDARY)
                this._button.menu.toggle();
            else
                this._toggle();
        });
        this._button.add_action(click);
        this._button.connect('key-press-event', (_actor, event) => {
            if (![Clutter.KEY_Return, Clutter.KEY_space].includes(event.get_key_symbol()))
                return Clutter.EVENT_PROPAGATE;
            this._toggle();
            return Clutter.EVENT_STOP;
        });

        // Not a switch item: it reports changes made by the program like clicks, which would start it over and over.
        this._switch = new PopupMenu.PopupMenuItem('');
        this._switch.connect('activate', () => this._toggle());
        this._button.menu.addMenuItem(this._switch);
        this._button.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        this._texts = {};
        for (const name of ['status', 'heard', 'said']) {
            const label = this._texts[name] = new St.Label({style_class: 'skytux-voice-text'});
            label.clutter_text.set({line_wrap: true, ellipsize: 0});
            const item = new PopupMenu.PopupBaseMenuItem({reactive: false, can_focus: false});
            item.add_child(label);
            this._button.menu.addMenuItem(item);
            label.bind_property('visible', item, 'visible', 2);
        }
        this._texts.heard.hide();
        this._texts.said.hide();

        this._show('off');
        Main.panel.addToStatusArea(this.uuid, this._button);
    }

    // GNOME also calls this when the screen is locked, so nothing listens then.
    disable() {
        this._stop();
        this._button.destroy();
        this._button = this._icon = this._switch = this._texts = null;
    }

    _show(state) {
        const [icon, text] = STATES[state] ?? STATES.off;
        this._icon.icon_name = icon;
        this._icon.style_class = `system-status-icon skytux-voice-${state}`;
        this._button.accessible_name = `SkyTux Voice: ${text}`;
        this._texts.status.text = text;
        this._switch.label.text = state === 'off' ? tr('Start listening', 'Dinlemeyi başlat') : tr('Stop', 'Durdur');
    }

    _toggle() {
        if (this._process)
            this._stop();
        else
            this._start();
    }

    _start() {
        try {
            // A scope of its own, so that it does not count as a part of GNOME Shell.
            this._process = Gio.Subprocess.new(
                ['systemd-run', '--user', '--scope', '--quiet', '--collect', PROGRAM],
                Gio.SubprocessFlags.STDIN_PIPE | Gio.SubprocessFlags.STDOUT_PIPE);
        } catch (error) {
            this._fail(error.message);
            return;
        }
        this._show('starting');
        this._read(this._process, new Gio.DataInputStream({base_stream: this._process.get_stdout_pipe()}));
    }

    // The program ends as soon as its input is closed.
    _stop() {
        const process = this._process;
        if (!process)
            return;
        this._process = null;
        this._show('off');
        process.get_stdin_pipe().close(null);
        const timer = GLib.timeout_add_seconds(GLib.PRIORITY_DEFAULT, PATIENCE, () => {
            process.force_exit();
            return GLib.SOURCE_REMOVE;
        });
        process.wait_async(null, () => GLib.source_remove(timer));
    }

    _read(process, lines) {
        lines.read_line_async(GLib.PRIORITY_DEFAULT, null, (_stream, result) => {
            let line = null;
            try {
                [line] = lines.read_line_finish_utf8(result);
            } catch (error) {
                console.warn(`SkyTux Voice: ${error.message}`);
            }
            if (process !== this._process)
                return; // switched off meanwhile
            if (line === null) {
                this._stop();
                return;
            }
            try {
                this._report(JSON.parse(line));
            } catch (error) {
                console.warn(`SkyTux Voice: ${error.message}`);
            }
            this._read(process, lines);
        });
    }

    _report({state, heard, said, error}) {
        if (state)
            this._show(state);
        if (heard) {
            this._texts.heard.text = `${tr('You', 'Sen')}: ${heard}`;
            this._texts.heard.show();
        }
        if (said) {
            this._texts.said.text = `Claude: ${said}`;
            this._texts.said.show();
        }
        if (error)
            this._fail(error);
    }

    _fail(text) {
        this._texts.said.text = text;
        this._texts.said.show();
        Main.notifyError('SkyTux Voice', text);
    }
}
