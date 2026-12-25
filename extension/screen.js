// What the assistant shows on the screen itself: its own mouse pointer, and what it hears, does and says.
import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import St from 'gi://St';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {POINTER, REST, TIP, draw, drawPointer} from './penguin.js';

const AFTER = 1500; // milliseconds the pointer stays after a step, so that it does not flicker between two
const STILL = 6000; // the same when no end was reported
const READ = 2500; // milliseconds a reply stays after it was read out

// Only for the eyes in front of the screen. The pictures SkyTux takes for Claude are painted separately, and what lies
// under the pointer or the text has to be in them. A test sets everywhere to see it in a picture.
const Layer = GObject.registerClass(class OkayTuxLayer extends Clutter.Actor {
    vfunc_paint(context) {
        const target = context.get_framebuffer();
        if (!this.everywhere && !global.stage.peek_stage_views().some(view => view.get_framebuffer() === target))
            return;
        this.seen = true;
        super.vfunc_paint(context);
    }
});

class Timer {
    start(milliseconds, action) {
        this.stop();
        this._id = GLib.timeout_add(GLib.PRIORITY_DEFAULT, milliseconds, () => {
            this._id = null;
            action();
            return GLib.SOURCE_REMOVE;
        });
    }

    stop() {
        if (this._id)
            GLib.source_remove(this._id);
        this._id = null;
    }
}

export class Screen {
    constructor() {
        // Not in Main.uiGroup: nothing here can be clicked, so SkyTux must not take it for something in the way.
        this._layer = new Layer({reactive: false});
        global.stage.add_child(this._layer);
        this._tracker = global.backend.get_cursor_tracker();
        this._seat = global.stage.context.get_backend().get_default_seat();
        this._working = this._virtual = this._held = this._broken = this._brief = this._spoken = false;
        this._pointerTimer = new Timer();
        this._checkTimer = new Timer();
        this._textTimer = new Timer();

        const size = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'}).get_int('cursor-size') / 24;
        this._size = size * St.ThemeContext.get_for_stage(global.stage).scale_factor;
        this._pointer = new St.DrawingArea({visible: false, width: POINTER[0] * this._size, height: POINTER[1] * this._size});
        this._pointer.connect('repaint', area => {
            const cr = area.get_context();
            drawPointer(cr, ...area.get_surface_size());
            cr.$dispose();
        });
        this._layer.add_child(this._pointer);

        this._bubble = new St.BoxLayout({style_class: 'okaytux-bubble', visible: false});
        const penguin = new St.DrawingArea({style_class: 'okaytux-penguin', y_align: Clutter.ActorAlign.START});
        penguin.connect('repaint', area => {
            const cr = area.get_context();
            draw(cr, ...area.get_surface_size(), [1, 1, 1], {...REST, awake: 1, eyes: 1});
            cr.$dispose();
        });
        this._text = new St.Label({style_class: 'okaytux-bubble-text', y_align: Clutter.ActorAlign.CENTER});
        this._text.clutter_text.set({line_wrap: true, ellipsize: 0});
        this._bubble.add_child(penguin);
        this._bubble.add_child(this._text);
        this._layer.add_child(this._bubble);

        // The mouse on the table and SkyTux's input are different devices to GNOME.
        this._signals = [
            [global.backend, global.backend.connect('last-device-changed', (_backend, device) => {
                this._virtual = Boolean(device?.get_device_name()?.startsWith('Virtual '));
                if (!this._virtual)
                    this._letGo();
            })],
            [this._tracker, this._tracker.connect('position-invalidated', () => this._moved())],
            // It may be the question whether an application may be used. Nothing may cover that.
            [global.display, global.display.connect('window-created', () => this._brief && this.hush())],
        ];
    }

    destroy() {
        this._letGo();
        for (const timer of [this._pointerTimer, this._checkTimer, this._textTimer])
            timer.stop();
        this._signals.forEach(([object, id]) => object.disconnect(id));
        this._layer.destroy();
    }

    // The assistant begins or ends a step that uses the mouse. The pointer changes once it really moves it: until then
    // the user may still have to answer SkyTux's question.
    work(working) {
        this._working = working;
        if (!working && this._held)
            this._pointerTimer.start(AFTER, () => this._letGo());
    }

    _moved() {
        if (this._working && this._virtual && !this._broken) {
            this._take();
            this._pointerTimer.start(STILL, () => this._letGo());
        }
        if (!this._held)
            return;
        const [x, y] = global.get_pointer();
        this._pointer.set_position(x - TIP[0] * this._size, y - TIP[1] * this._size);
        if (this._brief)
            this._place();
    }

    _take() {
        if (this._held)
            return;
        this._held = true;
        this._layer.seen = false;
        this._pointer.show();
        // Without a visible pointer GNOME takes the mouse away from the windows, and clicks would get lost.
        this._seat.inhibit_unfocus();
        this._tracker.inhibit_cursor_visibility();
        // Never leave the user without a pointer, should GNOME paint in a way this does not know.
        this._checkTimer.start(400, () => {
            if (this._held && !this._layer.seen) {
                this._broken = true;
                this._letGo();
            }
        });
    }

    _letGo() {
        this._pointerTimer.stop();
        if (!this._held)
            return;
        this._held = false;
        this._pointer.hide();
        this._tracker.uninhibit_cursor_visibility();
        this._seat.uninhibit_unfocus();
        if (this._brief)
            this.hush();
    }

    // Shows text next to the pointer. What is only about the current step is brief: it moves along and gives way. What is
    // read out at the same time is held until release().
    say(text, {brief = false, held = false} = {}) {
        this._brief = brief;
        this._spoken = held;
        this._text.text = text;
        this._bubble[brief ? 'add_style_class_name' : 'remove_style_class_name']('okaytux-brief');
        const fresh = !this._bubble.visible;
        this._bubble.show();
        this._place();
        if (fresh) {
            this._bubble.opacity = 0;
            this._bubble.ease({opacity: 255, duration: 150, mode: Clutter.AnimationMode.EASE_OUT_QUAD});
        }
        if (held)
            this._textTimer.stop();
        else
            this._textTimer.start(brief ? STILL : this._reading(), () => this.hush());
    }

    // Time to read the text, and to look there first
    _reading() {
        return Math.min(25000, 3000 + this._text.text.length * 75);
    }

    // The voice has ended: at the end of the text, or because the rest is to be read.
    release(unread) {
        if (!this._spoken)
            return;
        this._spoken = false;
        this._textTimer.start(unread ? this._reading() : READ, () => this.hush());
    }

    hush() {
        this._textTimer.stop();
        this._brief = this._spoken = false;
        this._bubble.remove_all_transitions();
        this._bubble.hide();
    }

    _place() {
        const [x, y] = global.get_pointer();
        const area = Main.layoutManager.monitors.find(m => x >= m.x && x < m.x + m.width && y >= m.y && y < m.y + m.height)
            ?? Main.layoutManager.primaryMonitor;
        this._bubble.set_size(-1, -1);
        const [, width] = this._bubble.get_preferred_width(-1);
        const [, height] = this._bubble.get_preferred_height(width); // more lines of text need more
        this._bubble.set_size(width, height);
        const gap = 10 * this._size;
        const beside = (from, size, start, length, away) => {
            const place = from + away + size + gap > start + length ? from - size - gap : from + away;
            return Math.round(Math.max(start + gap, place));
        };
        this._bubble.set_position(beside(x, width, area.x, area.width, 26 * this._size),
            beside(y, height, area.y, area.height, 48 * this._size));
    }
}
