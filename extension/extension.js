import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {REST, draw, pose} from './penguin.js';
import {Screen} from './screen.js';

// A package puts both this file and the program into the system, install.sh puts both into the home folder.
const PROGRAM = import.meta.url.startsWith('file:///usr/') ? '/usr/bin/okaytux'
    : GLib.build_filenamev([GLib.get_user_data_dir(), 'okaytux', 'app', 'bin', 'okaytux']);
const SETTINGS = GLib.build_filenamev([GLib.get_user_config_dir(), 'okaytux', 'config.json']);
const APP = 'io.github.abdullahnil.OkayTux';
const PATH = '/io/github/abdullahnil/OkayTux';
// For the application's window. Status and Changed carry JSON: {state, shortcut, silent, messages: [[who, text], ...]}.
// SetShortcut tells whether the keys were free; the empty string gives them up. It lasts until Reload reads the settings.
const INTERFACE = `<node><interface name="${APP}">
<method name="Toggle"/>
<method name="Reload"/>
<method name="SetShortcut"><arg type="s" direction="in"/><arg type="b" direction="out"/></method>
<method name="Status"><arg type="s" direction="out"/></method>
<signal name="Changed"><arg type="s"/></signal>
</interface></node>`;
const REMEMBERED = 40; // messages
const PATIENCE = 8; // seconds the program has to end by itself
const SHORTCUT = '<Control><Alt>o'; // the same as in config.py
const FRAME = 33; // milliseconds
// The side of the panel and the place there
const PLACES = {'far-left': ['_leftBox', 0], left: ['_leftBox', -1], right: ['_rightBox', 0], 'far-right': ['_rightBox', -1]};

function settings() {
    try {
        const [, data] = GLib.file_get_contents(SETTINGS);
        return JSON.parse(new TextDecoder().decode(data));
    } catch {
        return {};
    }
}

// The language the user speaks with the assistant, or that of the desktop.
const TURKISH = (settings().language || GLib.get_language_names()[0]).startsWith('tr');
const tr = (english, turkish) => TURKISH ? turkish : english;

const STATES = {
    off: tr('Off. Click to talk.', 'Kapalı. Konuşmak için tıkla.'),
    starting: tr('Starting…', 'Başlıyor…'),
    listening: tr('Listening', 'Dinliyor'),
    hearing: tr('Hearing you', 'Seni duyuyor'),
    thinking: tr('Working', 'Çalışıyor'),
    speaking: tr('Speaking', 'Konuşuyor'),
};

// What Claude does at the moment, for the text next to the pointer
const STEPS = {
    look: tr('Looking…', 'Bakıyor…'),
    open: tr('Opening {app}…', '{app} açılıyor…'),
    click: tr('Clicking…', 'Tıklıyor…'),
    drag: tr('Dragging…', 'Sürüklüyor…'),
    scroll: tr('Scrolling…', 'Kaydırıyor…'),
    type: tr('Typing…', 'Yazıyor…'),
    key: tr('Pressing keys…', 'Tuşlara basıyor…'),
};

// '<Control><Alt>o' as 'Ctrl+Alt+O'
function keys(shortcut) {
    return shortcut.replace(/<(\w+)>/g, (_all, name) => `${name === 'Control' ? 'Ctrl' : name}+`)
        .replace(/[^+]+$/, key => key.length === 1 ? key.toUpperCase() : key);
}

// The penguin in the panel. It repaints only while something about it moves.
class Penguin {
    constructor(button) {
        this._button = button;
        this._state = 'off';
        this._since = 0;
        this._pose = REST;
        this.level = 0;
        this.actor = new St.DrawingArea({style_class: 'okaytux-penguin', y_align: Clutter.ActorAlign.CENTER});
        this.actor.set_pivot_point(0.5, 0.5);
        this.actor.connect('repaint', () => {
            const cr = this.actor.get_context();
            const {red, green, blue} = this.actor.get_theme_node().get_foreground_color();
            draw(cr, ...this.actor.get_surface_size(), [red / 255, green / 255, blue / 255], this._pose);
            cr.$dispose();
        });
        button.connect('notify::hover', () => this._move());
    }

    show(state) {
        if (state === this._state)
            return;
        this._state = state;
        this._since = GLib.get_monotonic_time();
        this.level = 0;
        this._move();
    }

    // Answers a click or the shortcut at once, before anything has started.
    nudge() {
        this.actor.remove_all_transitions();
        this.actor.set_scale(0.8, 0.8);
        this.actor.ease({scale_x: 1, scale_y: 1, duration: 350, mode: Clutter.AnimationMode.EASE_OUT_BACK});
    }

    stop() {
        if (this._timer)
            GLib.source_remove(this._timer);
        this._timer = null;
    }

    _move() {
        if (!St.Settings.get().enable_animations) {
            this._pose = pose(this._state, 1, 0.5, this._button.hover);
            this.actor.queue_repaint();
            return;
        }
        this._timer ??= GLib.timeout_add(GLib.PRIORITY_DEFAULT, FRAME, () => this._step());
    }

    _step() {
        const hover = this._button.hover;
        const goal = pose(this._state, (GLib.get_monotonic_time() - this._since) / 1e6, this.level, hover);
        if (hover && this._state !== 'thinking')
            [goal.x, goal.y] = this._pointer();
        let moved = false;
        const next = {};
        for (const key in goal) {
            const way = goal[key] - this._pose[key];
            next[key] = Math.abs(way) < 0.01 ? goal[key] : this._pose[key] + way * 0.45;
            moved ||= next[key] !== this._pose[key];
        }
        this._pose = next;
        if (moved)
            this.actor.queue_repaint();
        else if (this._state === 'off' && !hover)
            this._timer = null;
        return this._timer ? GLib.SOURCE_CONTINUE : GLib.SOURCE_REMOVE;
    }

    // Where the mouse is, as seen from the penguin's eyes: -1 to 1 in both directions.
    _pointer() {
        const [x, y] = global.get_pointer();
        const [left, top] = this.actor.get_transformed_position();
        const [width, height] = this.actor.get_transformed_size();
        const side = (value, from, size) => Math.max(-1, Math.min(1, (value - from - size / 2) / (size / 2)));
        return [side(x, left, width), side(y, top, height)];
    }
}

export default class OkayTuxExtension extends Extension {
    enable() {
        this._button = new PanelMenu.Button(0.5, 'OkayTux');
        this._penguin = new Penguin(this._button);
        this._button.add_child(this._penguin.actor);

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
        this._quiet = new PopupMenu.PopupMenuItem(tr('Silent mode', 'Sessiz mod'));
        this._quiet.connect('activate', () => {
            this._save({speak: this._silent});
            this._reload();
        });
        this._button.menu.addMenuItem(this._quiet);
        this._button.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        this._texts = {};
        for (const name of ['status', 'heard', 'said']) {
            const label = this._texts[name] = new St.Label({style_class: 'okaytux-text'});
            label.clutter_text.set({line_wrap: true, ellipsize: 0});
            const item = new PopupMenu.PopupBaseMenuItem({reactive: false, can_focus: false});
            item.add_child(label);
            this._button.menu.addMenuItem(item);
            label.bind_property('visible', item, 'visible', 2);
        }
        this._texts.heard.hide();
        this._texts.said.hide();
        this._button.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        this._button.menu.addAction(tr('Open OkayTux', "OkayTux'u aç"), () => this._openWindow());
        this._update = this._button.menu.addAction('', () => this._openWindow());
        this._update.hide();

        this._messages = [];
        this._object = Gio.DBusExportedObject.wrapJSObject(INTERFACE, {
            Toggle: () => this._toggle(),
            Reload: () => this._reload(),
            Status: () => this._status(),
            SetShortcut: shortcut => this._setShortcut(shortcut),
        });
        this._object.export(Gio.DBus.session, PATH);
        this._activated = global.display.connect('accelerator-activated', (_display, action) => {
            if (action !== this._action)
                return;
            this._announcing = true;
            this._toggle();
        });
        this._screen = new Screen();
        this._show('off');
        Main.panel.addToStatusArea(this.uuid, this._button);
        this._reload();
        // Extensions that start later may want the same end of the panel. Give in after a while: they may insist too.
        this._patience = 20;
        this._boxes = [Main.panel._leftBox, Main.panel._rightBox].map(box => [box, box.connect('child-added', (_box, child) => {
            if (child === this._button.container || !this._place?.startsWith('far-') || this._patience-- <= 0)
                return;
            this._later ??= GLib.idle_add(GLib.PRIORITY_DEFAULT, () => {
                this._later = null;
                this._put();
                return GLib.SOURCE_REMOVE;
            });
        })]);
    }

    // GNOME also calls this when the screen is locked, so nothing listens then.
    disable() {
        this._announcing = false;
        this._stop();
        this._setShortcut('');
        global.display.disconnect(this._activated);
        this._boxes.forEach(([box, id]) => box.disconnect(id));
        if (this._later)
            GLib.source_remove(this._later);
        this._screen.destroy();
        this._object.unexport();
        this._penguin.stop();
        this._button.destroy();
        this._object = this._button = this._penguin = this._switch = this._quiet = this._texts = this._update = null;
        this._messages = this._screen = this._boxes = this._later = null;
    }

    _status() {
        return JSON.stringify({state: this._state, shortcut: this._shortcut, silent: this._silent, messages: this._messages});
    }

    // Takes over what the window has written to the settings.
    _reload() {
        const {shortcut = SHORTCUT, position = 'right', speak = true, captions = true} = settings();
        if (shortcut !== this._shortcut)
            this._setShortcut(shortcut);
        if (position !== this._place) {
            this._place = position;
            this._put();
        }
        this._silent = !speak;
        this._quiet.setOrnament(this._silent ? PopupMenu.Ornament.CHECK : PopupMenu.Ornament.NONE);
        this._writes = this._silent || captions;
        if (!this._writes)
            this._screen.hush();
        this._process?.get_stdin_pipe().write_all(new TextEncoder().encode(speak ? 'speak\n' : 'silent\n'), null);
        this._changed();
    }

    _save(changes) {
        try {
            GLib.mkdir_with_parents(GLib.path_get_dirname(SETTINGS), 0o755);
            GLib.file_set_contents(SETTINGS, `${JSON.stringify({...settings(), ...changes}, null, 2)}\n`);
        } catch (error) {
            Main.notifyError('OkayTux', error.message);
        }
    }

    // Puts the penguin where the settings want it in the panel.
    _put() {
        const [side, index] = PLACES[this._place] ?? PLACES.right;
        const {container} = this._button;
        const box = Main.panel[side];
        if (container === (index ? box.get_last_child() : box.get_first_child()))
            return;
        container.get_parent()?.remove_child(container);
        box.insert_child_at_index(container, index);
    }

    // Works in every window and in the overview, but not on the lock screen. False if something else has these keys.
    _setShortcut(shortcut) {
        if (this._action)
            global.display.ungrab_accelerator(this._action);
        this._action = null;
        this._shortcut = '';
        if (shortcut) {
            const action = global.display.grab_accelerator(shortcut, Meta.KeyBindingFlags.IGNORE_AUTOREPEAT);
            if (action !== Meta.KeyBindingAction.NONE) {
                Main.wm.allowKeybinding(Meta.external_binding_name_for_action(action),
                    Shell.ActionMode.NORMAL | Shell.ActionMode.OVERVIEW);
                this._action = action;
                this._shortcut = shortcut;
            }
        }
        this._label();
        this._changed();
        return this._shortcut === shortcut;
    }

    _label() {
        const text = this._state === 'off' ? tr('Start listening', 'Dinlemeyi başlat') : tr('Stop', 'Durdur');
        this._switch.label.text = this._shortcut ? `${text}  (${keys(this._shortcut)})` : text;
    }

    // Whoever uses the shortcut does not look at the panel, so the middle of the screen says when to speak.
    _announce(state) {
        if (!this._announcing || !['starting', 'listening', 'off'].includes(state))
            return;
        Main.osdWindowManager.showAll(Gio.ThemedIcon.new(`${APP}-symbolic`),
            state === 'off' ? tr('Off', 'Kapandı') : state === 'listening' ? tr('Listening, just speak', 'Dinliyor, konuşabilirsin')
                : STATES[state], null, -1);
        this._announcing = state === 'starting';
    }

    _changed() {
        this._object.emit_signal('Changed', new GLib.Variant('(s)', [this._status()]));
    }

    _remember(who, text) {
        this._messages = [...this._messages, [who, text]].slice(-REMEMBERED);
    }

    _openWindow(...options) {
        try {
            const context = global.create_app_launch_context(0, -1);
            Gio.AppInfo.create_from_commandline([PROGRAM, ...options].map(part => GLib.shell_quote(part)).join(' '),
                'OkayTux', Gio.AppInfoCreateFlags.NONE).launch([], context);
        } catch (error) {
            Main.notifyError('OkayTux', error.message);
        }
    }

    _show(state) {
        this._state = state;
        const text = STATES[state] ?? STATES.off;
        this._penguin.show(state);
        this._button.accessible_name = `OkayTux: ${text}`;
        this._texts.status.text = text;
        this._label();
        this._announce(state);
        this._changed();
    }

    _toggle() {
        this._penguin.nudge();
        if (this._process)
            this._stop();
        else
            this._start();
    }

    _start() {
        try {
            // A scope of its own, so that it does not count as a part of GNOME Shell.
            this._process = Gio.Subprocess.new(
                ['systemd-run', '--user', '--scope', '--quiet', '--collect', PROGRAM, 'listen'],
                Gio.SubprocessFlags.STDIN_PIPE | Gio.SubprocessFlags.STDOUT_PIPE);
        } catch (error) {
            this._fail(error.message);
            this._changed();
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
        this._screen.work(false);
        this._screen.hush();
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
                console.warn(`OkayTux: ${error.message}`);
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
                console.warn(`OkayTux: ${error.message}`);
            }
            this._read(process, lines);
        });
    }

    _report({state, level, step, heard, said, silent, error, setup, update, announce}) {
        if (level !== undefined) { // several times a second, and only the penguin wants to know
            this._penguin.level = level;
            return;
        }
        if (update !== undefined) { // a newer version, or null
            const text = tr(`OkayTux ${update} is available`, `OkayTux ${update} çıktı`);
            this._update.label.text = text;
            this._update.visible = update !== null;
            if (announce)
                Main.notify(text, tr('Open OkayTux to update.', "Güncellemek için OkayTux'u aç."));
            return;
        }
        if (step !== undefined) { // null at its end
            this._screen.work(['click', 'drag', 'scroll'].includes(step?.mouse));
            if (step && this._writes)
                this._screen.say(STEPS[step.name].replace('{app}', () => step.app), {brief: true});
            return;
        }
        if (heard) {
            this._texts.heard.text = `${tr('You', 'Sen')}: ${heard}`;
            this._texts.heard.show();
            this._remember('you', heard);
            if (this._writes)
                this._screen.say(`“${heard}”`);
        }
        if (said) {
            this._texts.said.text = `Claude: ${said}`;
            this._texts.said.show();
            this._remember('claude', said);
            if (silent || this._writes)
                this._screen.say(said, {held: state === 'speaking'});
        }
        if (setup)
            this._openWindow('--setup');
        else if (error)
            this._fail(error);
        this._show(state ?? this._state);
        if (this._state !== 'speaking')
            this._screen.release(this._silent);
    }

    _fail(text) {
        this._texts.said.text = text;
        this._texts.said.show();
        this._remember('error', text);
        Main.notifyError('OkayTux', text);
    }
}
