// The logo's penguin, small enough for the panel and alive: its eyes, beak and headset show what the assistant does.
// This file only draws and knows nothing of GNOME Shell, so that a script can draw it too.

// The part of the logo that is shown, in the logo's own coordinates.
const LEFT = 15, TOP = 27, WIDTH = 98, HEIGHT = 66;
export const RATIO = WIDTH / HEIGHT;

const BODY = [0.137, 0.149, 0.161];
const WHITE = [1, 1, 1];
const BAND = [0.953, 0.941, 0.98];
const ORANGE = [1, 0.62, 0.17];
const BEAK = [0.961, 0.651, 0.137];
const MOUTH = [0.788, 0.337, 0.102];
const GREY = [0.62, 0.62, 0.65];

const mix = (from, to, part) => from.map((value, i) => value + (to[i] - value) * part);

// How the penguin looks in each state. Every number moves smoothly from one to the next.
//   awake: 0 grey and asleep, 1 in colour    eyes: how far they are open    x, y: where they look
//   beak: how far it is open                 inner, outer: how strong the sound waves are
export const REST = {awake: 0, eyes: 0, x: 0, y: 0, beak: 0, inner: 0, outer: 0};

// The pose to move towards. time is in seconds since the state began, level is the loudness of the user's voice, 0 to 1.
export function pose(state, time, level, hover) {
    const pulse = speed => 0.5 - 0.5 * Math.cos(time * speed);
    const blink = time % 4.2 > 4.05 ? 0 : 1;
    switch (state) {
    case 'starting': // wakes up; the waves run outwards
        return {...REST, awake: 1, eyes: Math.min(1, 0.35 + time / 3), inner: pulse(5), outer: pulse(5) * pulse(2.5)};
    case 'listening':
        return {...REST, awake: 1, eyes: blink, inner: 0.75};
    case 'hearing': // the waves follow the voice
        return {...REST, awake: 1, eyes: 1.12, inner: 0.55 + 0.45 * level, outer: Math.max(0, level * 1.3 - 0.15)};
    case 'thinking': // looks up and from side to side
        return {...REST, awake: 1, eyes: blink, x: Math.sin(time * 2.2), y: -0.9};
    case 'speaking':
        return {...REST, awake: 1, eyes: blink, beak: Math.abs(Math.sin(time * 8.5) * (0.65 + 0.35 * Math.sin(time * 3.1)))};
    default: // peeks at the mouse pointer
        return hover ? {...REST, awake: 0.45, eyes: 0.8} : REST;
    }
}

function ellipse(cr, x, y, rx, ry) {
    cr.save();
    cr.translate(x, y);
    cr.scale(rx, ry);
    cr.newSubPath();
    cr.arc(0, 0, 1, 0, 2 * Math.PI);
    cr.restore();
}

function pill(cr, x, y, width, height) {
    const r = Math.min(width, height) / 2;
    cr.newSubPath();
    cr.arc(x + r, y + r, r, Math.PI, 1.5 * Math.PI);
    cr.arc(x + width - r, y + r, r, 1.5 * Math.PI, 2 * Math.PI);
    cr.arc(x + width - r, y + height - r, r, 0, 0.5 * Math.PI);
    cr.arc(x + r, y + height - r, r, 0.5 * Math.PI, Math.PI);
    cr.closePath();
}

// ink is the colour of the panel's text; the waves have it, so that they are seen on any panel.
export function draw(cr, width, height, ink, {awake, eyes, x, y, beak, inner, outer}) {
    const paint = (colour, alpha = 1) => cr.setSourceRGBA(...colour, alpha);
    const scale = Math.min(width / WIDTH, height / HEIGHT);
    cr.translate((width - WIDTH * scale) / 2, (height - HEIGHT * scale) / 2);
    cr.scale(scale, scale);
    cr.translate(-LEFT, -TOP);
    cr.setLineCap(1); // round

    // sound waves on both sides
    for (const [strength, radius, middle, thick] of [[inner, 22, 47.5, 5], [outer, 34, 53, 5]]) {
        if (strength < 0.02)
            continue;
        paint(ink, Math.min(1, strength));
        cr.setLineWidth(thick);
        for (const side of [-1, 1]) {
            const half = radius === 22 ? 0.62 : 0.62;
            const centre = 64 + side * (middle - radius - 6);
            const angle = side > 0 ? 0 : Math.PI;
            cr.newSubPath();
            cr.arc(centre, 60, radius, angle - half, angle + half);
            cr.stroke();
        }
    }

    // head, with a thin edge that parts it from a dark panel
    ellipse(cr, 64, 61, 25, 25);
    paint(BODY);
    cr.fillPreserve();
    paint(ink, 0.35);
    cr.setLineWidth(2);
    cr.stroke();

    // eyes
    const white = mix(GREY, WHITE, awake);
    for (const side of [-1, 1]) {
        const middle = 64 + side * 9.5;
        if (eyes < 0.18) { // closed: a line that hangs down
            paint(white);
            cr.setLineWidth(3.6);
            cr.newSubPath();
            cr.arc(middle, 54, 6.5, 0.2 * Math.PI, 0.8 * Math.PI);
            cr.stroke();
            continue;
        }
        const open = Math.min(1.12, eyes);
        ellipse(cr, middle, 57, 8, 10 * open);
        paint(white);
        cr.fill();
        cr.save();
        ellipse(cr, middle, 57, 8, 10 * open);
        cr.clip();
        ellipse(cr, middle - side * 1.8 + x * 3.4, 58.5 + y * 4, 4, 4.4);
        paint(BODY);
        cr.fill();
        cr.restore();
    }

    // beak
    const gap = 9 * beak;
    if (gap > 0.6) {
        cr.moveTo(54, 71);
        cr.curveTo(57, 73 + gap * 1.5, 71, 73 + gap * 1.5, 74, 71);
        cr.closePath();
        paint(MOUTH);
        cr.fill();
    }
    cr.moveTo(51.5, 70.5);
    cr.curveTo(58, 63.5, 70, 63.5, 76.5, 70.5);
    cr.curveTo(70, 76.5 - gap * 0.4, 58, 76.5 - gap * 0.4, 51.5, 70.5);
    cr.closePath();
    paint(mix(GREY, BEAK, awake));
    cr.fill();

    // headset
    paint(mix(GREY, BAND, awake));
    cr.setLineWidth(5.5);
    cr.moveTo(37.5, 60);
    cr.arc(64, 57, 26.5, Math.PI, 2 * Math.PI);
    cr.lineTo(90.5, 60);
    cr.stroke();
    cr.setLineWidth(3.6);
    cr.moveTo(38.5, 71);
    cr.curveTo(39.5, 81, 45, 86.5, 53, 86.5);
    cr.stroke();
    paint(mix(GREY, ORANGE, awake));
    pill(cr, 31.5, 52, 12.5, 21);
    pill(cr, 84, 52, 12.5, 21);
    pill(cr, 50, 81.5, 14, 9.5);
    cr.fill();
}

// The mouse pointer while the assistant holds it: orange and black, with the penguin next to it. The tip is at TIP.
export const POINTER = [50, 46], TIP = [3, 3];

export function drawPointer(cr, width, height) {
    cr.scale(width / POINTER[0], height / POINTER[1]);
    cr.save();
    cr.translate(16, 23);
    draw(cr, 33, 22, WHITE, {...REST, awake: 1, eyes: 1, x: -0.7, y: -0.7});
    cr.restore();
    const [first, ...others] = [[3, 3], [3, 28], [9, 22.5], [13, 31.5], [17.6, 29.5], [13.7, 20.7], [22, 20.7]];
    cr.moveTo(...first);
    others.forEach(point => cr.lineTo(...point));
    cr.closePath();
    cr.setLineJoin(1); // round
    cr.setLineWidth(5);
    cr.setSourceRGBA(0.07, 0.07, 0.08, 1);
    cr.strokePreserve();
    cr.setSourceRGBA(...ORANGE, 1);
    cr.fill();
}
