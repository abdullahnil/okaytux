(() => {
"use strict";
const $ = (s, root = document) => root.querySelector(s), $$ = (s, root = document) => [...root.querySelectorAll(s)];
const LANGUAGES = {{LANGUAGES}};
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const store = {
  get(k) { try { return localStorage.getItem("okaytux-" + k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem("okaytux-" + k, v); } catch {} },
};

/* ---------- words ---------- */
// The page is written in Turkish. These are the English words for the same places.
const EN = {
  skip: "Skip to content", "nav.tux": "Open the penguin and let it use this page", "nav.demos": "Demos", "nav.safety": "Safety", "nav.install": "Install", "nav.faq": "Questions", "nav.menu": "What should I do on this page?",
  "hero.title": "You say it, it does it.",
  "hero.lead": "OkayTux is a penguin in the GNOME top bar. Click it or press Ctrl+Alt+O, then just speak. Claude uses your windows for you and answers aloud.",
  "hero.ask": "Ask it for something:", "desk.tux": "Start or stop the penguin", "hero.mode": "Kind of reply",
  "hero.idle": "Asleep. Pick a sentence or click the penguin to wake it.", "mode.voice": "Spoken replies", "mode.silent": "Silent mode",
  "hero.note": "This is an enactment: it does not listen to your microphone, and the desktop is not real. The drawing of the penguin and the voice that reads the replies are the app's own. Move your mouse over the desktop while it works and it stops, as it does in the app.",
  "files.name": "Files", "files.home": "Home", "files.docs": "Documents", "files.down": "Downloads", "files.pics": "Pictures", "files.colname": "Name", "files.colsize": "Size",
  "web.name": "Browser", "paint.name": "Drawing", "paint.clear": "Clear", "note.name": "Notes",
  "page.title": "It can use this page too", "page.text": "Pick a request. The pointer turns orange and presses the buttons for you. The moment you move your mouse you get your pointer back and Claude stops.",
  "page.stop": "Esc stops it too. In the app it is enough to say “stop”, “dur” or “iptal”.", "page.pic": "An orange and black arrow with a penguin wearing a headset",
  "faces.title": "Its face tells you what it does", "faces.text": "The penguin in the top bar looks different in every state. Point at it while it sleeps and it half opens its eyes.",
  "faces.pic": "The penguin, large", "faces.group": "States", "faces.loud": "How loud you are", "faces.mic": "Try it with my voice", "faces.micnote": "If you switch the microphone on, only the loudness is measured. Nothing is recorded or leaves your browser.",
  "silent.title": "Speakers off? It writes.", "silent.text": "In silent mode nothing is read out. What you said, what Claude is doing and its reply appear as text next to your pointer. Switch it on in the penguin's right-click menu, even in the middle of a conversation.",
  "silent.sample": "Hear the spoken version", "silent.arena": "Silent mode demo", "silent.hint": "Move your mouse here, or tap",
  "yours.title": "You choose its place and its keys", "yours.place": "Place in the top bar", "place.1": "Far left", "place.2": "Left", "place.3": "Right", "place.4": "Far right",
  "yours.key": "Keyboard shortcut", "yours.keynote": "Click to change it, then press the new keys. The shortcut works on this page too.",
  "perm.title": "Only your click gives permission", "perm.text": "When Claude wants to use an application you have not allowed, SkyTux opens this window. No voice can answer it: not yours, and not one from a video. In the settings you can allow applications beforehand or take it back; password managers cannot be allowed.",
  "perm.apps": "Choose an application", "perm.a1": "Browser", "perm.a2": "Terminal", "perm.a3": "Password manager", "perm.voice": "Say “yes, allow it”",
  "flow.title": "What leaves your computer?", "flow.text": "Pick a sound and watch how far it gets.", "flow.pc": "Your computer", "flow.cloud": "Anthropic",
  "flow.mic": "Microphone", "flow.mic2": "only when you switch it on", "flow.vad": "Speech finder", "flow.stt": "Dictation", "flow.stt2": "Claude Code's own", "flow.llm2": "decides what to do", "flow.sky2": "asks permission, uses mouse and keyboard", "flow.tts": "Reading aloud",
  "langs.title": "Understands 20 languages, speaks 19",
  "inst.title": "Install", "inst.not": "OkayTux is not published yet. The commands below will work once the source code is open.",
  "inst.early": "This is an early version ({{VERSION}}). It looks for a newer one once a day and installs it if you agree. If you have 0.8.1, run the commands one last time. If something goes wrong, <a href=\"https://github.com/abdullahnil/okaytux/issues\">report it on GitHub</a>.",
  "inst.s1": "Sign in to Claude Code.", "inst.s1t": "If you do not have it, <a href=\"https://code.claude.com/docs/en/setup\">install it first</a>. Use your claude.ai account; dictation does not work with an API key.", "inst.s2": "Run the commands.", "inst.s2t": "Pick your distribution and paste them into a terminal. The other packages it needs are installed too.",
  "inst.s3": "Open OkayTux from the application menu.", "inst.s3t": "The setup assistant checks what is missing, asks for language, voice and microphone, and downloads the speech models. You also choose there which applications Claude may use.", "inst.s4": "Log out and in once.", "inst.s4t": "The penguin moves into the top bar.",
  "inst.distro": "Distribution", "inst.copy": "Copy", "inst.need": "Needs GNOME 50 or 51, but no graphics card.", "inst.remove": "To remove it:", "inst.files": "The packages, release notes and SHA-256 sums are <a href=\"https://github.com/abdullahnil/okaytux/releases/latest\">on GitHub</a>.", "inst.pic1": "The setup assistant", "inst.pic3": "The page where you choose what Claude may use", "inst.pic2": "The window that shows the conversation",
  "faq.title": "Questions",
  q1: "Does it wake up when I call its name?", a1: "No. It starts to listen when you click the penguin or press the shortcut, and stops the same way. It also switches itself off after five minutes without use and when the screen is locked.",
  q2: "Does it cost anything?", a2: "OkayTux is free software (GPL-3.0 or later). It works with your own Claude account, and what you use counts towards the limits of that account.",
  q3: "Can someone else in the room, or a video, give it commands?", a3: "Yes. While it is on it listens to whoever it hears, and that speech goes to Anthropic too. Switch it off when you are done. Permission for a new application still takes your click.",
  q4: "Can it read my files or run commands?", a4: "Claude only gets SkyTux's four tools: list windows, look at a window, open an application, use mouse and keyboard. Its tools for the shell, files and plugins are off. If you allow it to use a terminal or the file manager, it can do there what you can do.",
  q5: "What if it gets something wrong?", a5: "It can make mistakes and misunderstand you. Watch what it does and check the facts it tells you. To stop it, move your mouse, say “stop” or click the penguin.",
  q6: "Does it work on KDE or Hyprland?", a6: "Not for now, only on GNOME 50 and 51. If you want Claude to use your desktop without the voice, <a href=\"https://github.com/Yusuf-Yonturk/skytux\">SkyTux</a> supports KDE Plasma and Hyprland.",
  q7: "Why does my Bluetooth headset sound worse?", a7: "Bluetooth lowers the sound quality while the headset's microphone is on. Choose the computer's own microphone in the settings.",
  "cred.title": "SkyTux is its eyes and hands", "cred.text": "<a href=\"https://github.com/Yusuf-Yonturk/skytux\">SkyTux</a> does the seeing, clicking and typing, and asks for permission. Yusuf Yontürk and contributors wrote it; OkayTux includes a copy with small changes and would not exist without it. <a href=\"https://github.com/snakers4/silero-vad\">Silero VAD</a> finds the speech, <a href=\"https://github.com/OHF-Voice/piper1-gpl\">Piper</a> reads the replies.",
  "foot.made": "OkayTux {{VERSION}}, made by abdullahnil. GPL-3.0 or later.",
  "foot.disc": "OkayTux is an independent project. The developer of SkyTux does not maintain it. It is not affiliated with or endorsed by Anthropic. It starts the Claude Code you installed, unmodified, with your own sign-in, which it never sees.",
  "foot.voice": "The Turkish voice on this page is Piper's dfki voice (CC BY-NC-SA 4.0), the English one is LJSpeech (public domain). Typefaces: Gabarito and Atkinson Hyperlegible (SIL OFL 1.1). The page sets no cookies and sends no requests to anyone else.",
};
const W = {
  tr: {
    title: "OkayTux: sen söyle, o yapsın", theme: "Açık ya da koyu temaya geç",
    off: "Uyuyor", starting: "Başlıyor…", listening: "Dinliyor", hearing: "Seni duyuyor", thinking: "Çalışıyor", speaking: "Konuşuyor",
    listenLong: "Dinliyor, konuşabilirsin", took: "Fareyi aldın, Claude durdu", stopped: "Durdu", offNow: "Kapandı", stopSay: "“Dur” de", pick: "Dinliyor. Şimdi yukarıdan bir cümle seç.",
    look: "Bakıyor…", open: a => a + " açılıyor…", click: "Tıklıyor…", type: "Yazıyor…", drag: "Sürüklüyor…", scroll: "Kaydırıyor…",
    faces: { off: "Kapalı", starting: "Başlıyor", listening: "Dinliyor", hearing: "Seni duyuyor", thinking: "Çalışıyor", speaking: "Konuşuyor" },
    ask: { ev: "Bir ev çiz, üstüne güneş koy", dosya: "İndirilenler'deki en büyük dosyayı bul", hava: "Yarın Ankara'da hava nasıl olacak?", not: "Not al: yarın saat onda diş hekimi" },
    say: { ev: "Evi çizdim, üstüne bir de güneş koydum.", dosya: "En büyüğü tatil videosu, 1,8 gigabayt. Silmemi istersen söyle.", hava: "Yarın Ankara'da parçalı bulutlu, en yüksek altı derece. Şemsiyeye gerek yok.", not: "Yazdım. Yarın saat onda diş hekimi.", ornek: "Merhaba. Bu cümleyi internete çıkmadan, bilgisayarın kendisi okudu." },
    files: { home: [["Belgeler", ""], ["İndirilenler", ""], ["Resimler", ""]], docs: [["özgeçmiş.odt", 0.04], ["kira sözleşmesi.pdf", 1.2]], down: [["bilet.pdf", 0.3], ["fatura.pdf", 0.2], ["kedi.jpg", 4.1], ["tatil videosu.mp4", 1843], ["yazı tipleri.zip", 38]], pics: [["deniz.jpg", 5.2], ["kedi.jpg", 4.1]] },
    query: "ankara hava durumu", city: "Ankara, hava durumu", now: "Örnek veri", days: ["Bugün", "Yarın"], page: "Yeni sekme", noteText: "Yarın 10.00: diş hekimi",
    page_: { dark: "Koyu temaya geç", light: "Açık temaya geç", lang: "Sayfayı İngilizceye çevir", perm: "Terminal için ne sorulduğunu göster", ubuntu: "Ubuntu'da nasıl kurulduğunu bul" },
    pageSay: { theme: "Temayı değiştirdim.", lang: "Sayfa artık Türkçe.", perm: "Bu pencereye ben tıklayamam. Karar senin.", ubuntu: "Ubuntu komutları burada." },
    micOn: "Mikrofonu kapat", micNo: "Mikrofon açılamadı. Tarayıcı izin vermemiş olabilir; kaydırıcıyı kullanabilirsin.",
    chat: [["Yarınki toplantı kaçta?", 0], ["Takvim açılıyor…", 1], ["Bakıyor…", 1], ["Yarınki toplantı 14.30'da, Zeynep ile.", 0], ["Yarım saat ertele.", 0], ["Tıklıyor…", 1], ["Yazıyor…", 1], ["Erteledim: 15.00.", 0]],
    press: "Yeni tuşlara bas…", needMod: "Ctrl, Alt ya da Super ile birlikte bas. Esc vazgeçer.", keySet: "Oldu. Bu sayfada dene.", keyKept: "Kısayol aynı kaldı.",
    perm: {
      title: "SkyTux izni", q: "Yapay zeka asistanı {app} uygulamasını görüp kullanabilsin mi?",
      plain: "Gördükleri asistanın sağlayıcısına gider ve {app} içinde senin yapabildiğin her şeyi yapabilir: gönderme, satın alma, silme. Ekrandaki yazılar onu yanıltabilir.",
      risky: "Dikkat: {app} komut çalıştırabilir ya da sistemi değiştirebilir. Asistanın gördükleri sağlayıcısına gider ve ekrandaki yazılar onu yanıltıp zarar verdirebilir. Asistanın kendisi {app} içinde çalışıyorsa kendi izin sorularını da yanıtlayabilir.",
      all: "“Bütün sıradan uygulamalar” terminalleri, kod düzenleyicilerini, dosya yöneticilerini ve sistem ayarlarını kapsamaz. Onların her biri yine sorulur.",
      always: "Parola yöneticileri tanınabildikleri ölçüde yasak kalır. Fareyi oynatmak asistanın o an yaptığı işi yarıda keser.",
      look: "Şu pencereye bakmak istiyor: {app}", b: ["Reddet", "Bu sefer", "Her zaman", "Bütün sıradan uygulamalar"], app: { plain: "Tarayıcı", risky: "Terminal" },
      never: "Pencere açılmaz. SkyTux tanıdığı parola yöneticilerini hiç sormadan reddeder.",
      done: ["Reddettin. Claude'a başka yol denememesi söylenir, bir dakika boyunca yeniden sorulmaz.", "Yalnız bu iş için izin verdin. Sonrakinde yine sorar.", "Bu uygulama için bir daha sormaz.", "Sıradan uygulamalar için bir daha sormaz. Terminal, kod düzenleyici, dosya yöneticisi ve sistem ayarları yine sorulur."],
      heard: "“Evet, izin ver” duyuldu ama pencere yerinde. Düğmeye tıklaman gerekiyor.", heardNever: "Söylemen bir şeyi değiştirmez, parola yöneticisi yasak kalır.",
    },
    flow: {
      key: { b: "Klavye sesi", p: "tık tık", t: { mic: "Mikrofon sesi alır.", vad: "Konuşma bulucu bunun konuşma olmadığını anlar. Ses burada silinir, bilgisayarından çıkmaz." } },
      you: { b: "Sen konuşunca", p: "“Müziği aç”", t: { mic: "Mikrofon sesi alır.", vad: "Konuşma bulundu. Yalnız bu parça yola çıkar.", stt: "Sesin Anthropic'te yazıya dökülür.", llm: "Claude yazıyı okur ve ne yapacağına karar verir.", sky: "SkyTux gerekirse izin sorar, sonra fareyi ve klavyeyi kullanır.", tts: "Yanıtı Piper bilgisayarında okur. Bu ses hiçbir yere gitmez." } },
      vid: { b: "Videodaki biri konuşunca", p: "“Merhaba”", t: { mic: "Mikrofon videonun sesini de alır.", vad: "Bu da konuşma. OkayTux kimin konuştuğunu ayırt edemez.", stt: "O ses de Anthropic'e gider ve komut sayılabilir. İşin bitince kapat." } },
      eye: { b: "Claude pencereye bakınca", p: "pencere görüntüsü", t: { sky: "SkyTux yalnız izin verdiğin pencerenin görüntüsünü alır.", llm: "Görüntü Claude'a gider. O pencerede ne varsa Anthropic de görür." } },
    },
    lang: l => l.voice ? `${l.name}: konuşursun, yanıtı Piper okur. Ses ${l.mb} MB, lisansı ${l.licence === "Public domain" ? "kamu malı" : l.licence}${/NC/.test(l.licence) ? ", ticari kullanıma kapalı" : ""}.` : `${l.name}: konuşursun, yanıt yazıyla gelir. Bu dilde sesli yanıt yok.`,
    copied: "Kopyalandı", copy: "Kopyala", copyNo: "Kopyalanamadı, elle seç",
  },
  en: {
    title: "OkayTux: you say it, it does it", theme: "Switch between light and dark",
    off: "Asleep", starting: "Starting…", listening: "Listening", hearing: "Hearing you", thinking: "Working", speaking: "Speaking",
    listenLong: "Listening, just speak", took: "You took the mouse, Claude stopped", stopped: "Stopped", offNow: "Off", stopSay: "Say “stop”", pick: "Listening. Now pick a sentence above.",
    look: "Looking…", open: a => `Opening ${a}…`, click: "Clicking…", type: "Typing…", drag: "Dragging…", scroll: "Scrolling…",
    faces: { off: "Off", starting: "Starting", listening: "Listening", hearing: "Hearing you", thinking: "Working", speaking: "Speaking" },
    ask: { ev: "Draw a house with a sun above it", dosya: "Find the biggest file in Downloads", hava: "What will the weather be in Ankara tomorrow?", not: "Take a note: dentist tomorrow at ten" },
    say: { ev: "I drew the house, and put a sun above it.", dosya: "The biggest one is the holiday video, 1.8 gigabytes. Tell me if you want it deleted.", hava: "Tomorrow Ankara is partly cloudy, with a high of six degrees. You won't need an umbrella.", not: "Written down. Dentist, tomorrow at ten.", ornek: "Hello. The computer itself read this sentence out, without going online." },
    files: { home: [["Documents", ""], ["Downloads", ""], ["Pictures", ""]], docs: [["cv.odt", 0.04], ["rental contract.pdf", 1.2]], down: [["cat.jpg", 4.1], ["fonts.zip", 38], ["holiday video.mp4", 1843], ["invoice.pdf", 0.2], ["ticket.pdf", 0.3]], pics: [["cat.jpg", 4.1], ["sea.jpg", 5.2]] },
    query: "ankara weather", city: "Weather in Ankara", now: "Sample data", days: ["Today", "Tomorrow"], page: "New tab", noteText: "Tomorrow 10:00: dentist",
    page_: { dark: "Switch to the dark theme", light: "Switch to the light theme", lang: "Put the page into Turkish", perm: "Show me what it asks for a terminal", ubuntu: "Find out how to install it on Ubuntu" },
    pageSay: { theme: "I changed the theme.", lang: "The page is in English now.", perm: "I cannot click in this window. The choice is yours.", ubuntu: "Here are the commands for Ubuntu." },
    micOn: "Switch the microphone off", micNo: "The microphone could not be opened. The browser may not allow it; you can use the slider.",
    chat: [["When is the meeting tomorrow?", 0], ["Opening Calendar…", 1], ["Looking…", 1], ["Tomorrow's meeting is at 14:30, with Zeynep.", 0], ["Move it back half an hour.", 0], ["Clicking…", 1], ["Typing…", 1], ["Moved to 15:00.", 0]],
    press: "Press the new keys…", needMod: "Press them together with Ctrl, Alt or Super. Esc cancels.", keySet: "Done. Try it on this page.", keyKept: "The shortcut stays the same.",
    perm: {
      title: "SkyTux permission", q: "May the AI assistant see and use {app}?",
      plain: "What it sees goes to the assistant's provider, and in {app} it can do whatever you can: send, buy, delete. Text on the screen may mislead it.",
      risky: "Careful: {app} can run commands or change the system. What the assistant sees goes to its provider, and text on the screen may mislead it into doing damage. If the assistant itself runs in {app}, it could answer its own permission prompts.",
      all: "“All ordinary applications” leaves out terminals, code editors, file managers and system settings. Each of those still asks.",
      always: "Password managers stay off limits as far as they are recognized. Moving the mouse interrupts what the assistant is doing.",
      look: "It wants to look at the window: {app}", b: ["Deny", "This time", "Always", "All ordinary applications"], app: { plain: "Browser", risky: "Terminal" },
      never: "No window opens. SkyTux refuses the password managers it recognizes without asking.",
      done: ["You refused. Claude is told not to try another way, and it is not asked again for a minute.", "You allowed this one job. The next one asks again.", "It will not ask again for this application.", "It will not ask again for ordinary applications. Terminals, code editors, file managers and system settings still ask."],
      heard: "It heard “yes, allow it”, but the window stays. You have to click a button.", heardNever: "Saying it changes nothing. The password manager stays off limits.",
    },
    flow: {
      key: { b: "Keyboard noise", p: "click clack", t: { mic: "The microphone picks it up.", vad: "The speech finder sees that this is not speech. The sound is dropped here and never leaves your computer." } },
      you: { b: "You speak", p: "“Play music”", t: { mic: "The microphone picks it up.", vad: "Speech found. Only this piece goes on.", stt: "Anthropic turns your voice into text.", llm: "Claude reads the text and decides what to do.", sky: "SkyTux asks for permission if needed, then uses the mouse and keyboard.", tts: "Piper reads the reply on your computer. That sound goes nowhere." } },
      vid: { b: "Someone in a video speaks", p: "“Hello”", t: { mic: "The microphone picks up the video too.", vad: "This is speech as well. OkayTux cannot tell who is speaking.", stt: "That voice goes to Anthropic too and may count as a command. Switch it off when you are done." } },
      eye: { b: "Claude looks at a window", p: "picture of a window", t: { sky: "SkyTux takes a picture of a window you allowed, and of nothing else.", llm: "The picture goes to Claude. Whatever is in that window, Anthropic sees too." } },
    },
    lang: l => l.voice ? `${l.name}: you speak, Piper reads the reply. The voice is ${l.mb} MB, licence: ${l.licence}${/NC/.test(l.licence) ? ", not for commercial use" : ""}.` : `${l.name}: you speak, the reply comes as text. There is no spoken reply in this language.`,
    copied: "Copied", copy: "Copy", copyNo: "Could not copy, select it by hand",
  },
};
const TR = {};
$$("[data-i18n]").forEach(e => { TR[e.dataset.i18n] = e.innerHTML; });
const TR_ARIA = {};
$$("[data-i18n-aria]").forEach(e => { TR_ARIA[e.dataset.i18nAria] = e.getAttribute("aria-label"); });
let lang = store.get("lang") || ((navigator.language || "").toLowerCase().startsWith("tr") ? "tr" : "en");
const w = () => W[lang];

/* ---------- the penguin: the extension's own drawing on a canvas ---------- */
// penguin.js draws with cairo. These are the few cairo calls it makes, said to a canvas.
class Cairo {
  constructor(c) { this.c = c; this.fresh = true; c.beginPath(); }
  save() { this.c.save(); } restore() { this.c.restore(); }
  translate(x, y) { this.c.translate(x, y); } scale(x, y) { this.c.scale(x, y); }
  newSubPath() { this.fresh = true; }
  arc(x, y, r, from, to) { if (this.fresh) this.c.moveTo(x + r * Math.cos(from), y + r * Math.sin(from)); this.fresh = false; this.c.arc(x, y, r, from, to); }
  moveTo(x, y) { this.fresh = false; this.c.moveTo(x, y); } lineTo(x, y) { this.c.lineTo(x, y); } curveTo(...p) { this.c.bezierCurveTo(...p); }
  closePath() { this.c.closePath(); }
  setLineCap(n) { this.c.lineCap = ["butt", "round", "square"][n]; } setLineJoin(n) { this.c.lineJoin = ["miter", "round", "bevel"][n]; } setLineWidth(n) { this.c.lineWidth = n; }
  setSourceRGBA(r, g, b, a) { this.c.fillStyle = this.c.strokeStyle = `rgba(${r * 255},${g * 255},${b * 255},${a})`; }
  done() { this.c.beginPath(); this.fresh = true; }
  strokePreserve() { this.c.stroke(); } stroke() { this.c.stroke(); this.done(); }
  fillPreserve() { this.c.fill(); } fill() { this.c.fill(); this.done(); }
  clip() { this.c.clip(); this.done(); }
}
const moods = {}; // the state of each group of penguins
const mood = name => moods[name] ??= { state: "off", since: performance.now(), level: 0 };
function show(name, state) { const m = mood(name); if (m.state !== state) { m.state = state; m.since = performance.now(); m.level = 0; } }

const penguins = $$("canvas[data-tux]").map(canvas => {
  const p = { canvas, c: canvas.getContext("2d"), pose: REST, last: "", hover: false, seen: true, mood: mood(canvas.dataset.tux) };
  const area = canvas.closest("button") || canvas;
  area.addEventListener("pointerenter", () => { p.hover = true; });
  area.addEventListener("pointerleave", () => { p.hover = false; });
  return p;
});
const watch = new IntersectionObserver(list => list.forEach(e => { penguins.find(p => p.canvas === e.target).seen = e.isIntersecting; }));
penguins.forEach(p => watch.observe(p.canvas));
let before = 0;
function paint(now) {
  requestAnimationFrame(paint);
  if (now - before < 32) return;
  const steps = Math.min(8, Math.round((now - before) / 33)); // the extension moves 0.45 of the way every 33 ms
  before = now;
  const part = 1 - 0.55 ** Math.max(1, steps);
  for (const p of penguins) {
    if (!p.seen) continue;
    const m = p.mood, aim = pose(m.state, calm.matches ? 1.4 : (now - m.since) / 1000, m.level, p.hover);
    p.pose = Object.fromEntries(Object.keys(REST).map(k => [k, Math.abs(aim[k] - p.pose[k]) < 0.004 ? aim[k] : p.pose[k] + (aim[k] - p.pose[k]) * part]));
    const key = JSON.stringify(p.pose);
    if (key === p.last) continue;
    p.last = key;
    p.c.clearRect(0, 0, p.canvas.width, p.canvas.height);
    const { width, height } = p.canvas, edge = width > 200 ? 0.04 : 0; // large ones get room for the ends of the waves
    p.c.save(); p.c.translate(width * edge, height * edge); draw(new Cairo(p.c), width * (1 - 2 * edge), height * (1 - 2 * edge), [1, 1, 1], p.pose); p.c.restore();
  }
}
requestAnimationFrame(paint);
for (const id of ["deskHand", "pageHand", "bigHand"]) { const c = $("#" + id); drawPointer(new Cairo(c.getContext("2d")), c.width, c.height); }

/* ---------- sound ---------- */
let silent = false, playing = null;
function hush() { if (playing) { playing.pause(); playing = null; } }
const STOP = Symbol("stop");
class Job { // one request, from the first word to the reply
  constructor() { this.on = true; this.ends = []; }
  stop() { this.on = false; hush(); this.ends.splice(0).forEach(f => f()); }
  check() { if (!this.on) throw STOP; }
  async wait(ms) { this.check(); await new Promise(ok => { this.ends.push(ok); setTimeout(ok, ms); }); this.check(); }
}
async function speak(job, key, aloud) {
  const text = w().say[key] || key;
  if (!aloud || !w().say[key]) return job.wait(1200 + text.length * 45);
  const sound = playing = new Audio(`ses/${lang}-${key}.mp3`);
  await Promise.race([
    new Promise(ok => { job.ends.push(ok); sound.onended = ok; sound.onerror = () => setTimeout(ok, 1200 + text.length * 45); sound.play().catch(sound.onerror); }),
    new Promise(ok => setTimeout(ok, 12000))]);
  job.check();
}

/* ---------- the hand ---------- */
class Hand {
  constructor(canvas, box) { this.canvas = canvas; this.box = box; this.x = 0; this.y = 0; this.size = 1; }
  place(x, y) { this.x = x; this.y = y; const k = this.canvas.clientWidth / POINTER[0] || 1; this.canvas.style.transform = `translate(${x - TIP[0] * k}px, ${y - TIP[1] * k}px)`; }
  show(x, y) { this.canvas.hidden = false; this.place(x, y); }
  hide() { this.canvas.hidden = true; }
  origin() { const r = this.box?.getBoundingClientRect(); return r ? [r.left, r.top] : [0, 0]; }
  // to: an element or a function that gives a point in the window; both may move while the hand is on its way.
  async go(job, to, ms) {
    const aim = () => {
      const [ox, oy] = this.origin();
      if (typeof to === "function") { const [x, y] = to(); return [x - ox, y - oy]; }
      const r = to.getBoundingClientRect(); return [r.left + Math.min(r.width * 0.5, 120) - ox, r.top + r.height * 0.58 - oy];
    };
    const [x, y] = [this.x, this.y], [ax, ay] = aim();
    ms ??= Math.min(1100, 380 + Math.hypot(ax - x, ay - y) * 0.8);
    if (calm.matches) ms = 1;
    const start = performance.now();
    for (;;) {
      await new Promise(ok => requestAnimationFrame(ok)); job.check();
      const t = Math.min(1, (performance.now() - start) / ms), e = t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2, [bx, by] = aim();
      this.place(x + (bx - x) * e, y + (by - y) * e);
      this.moved?.();
      if (t === 1) return;
    }
  }
  async press(job) {
    const ring = document.createElement("i");
    ring.className = "ring" + (this.box ? "" : " fixed"); ring.style.left = this.x + "px"; ring.style.top = this.y + "px";
    (this.box || document.body).append(ring); setTimeout(() => ring.remove(), 500);
    this.canvas.classList.remove("press"); void this.canvas.offsetWidth; this.canvas.classList.add("press");
    await job.wait(160);
  }
}

/* ---------- the desktop ---------- */
const desk = $("#desk"), deskHand = new Hand($("#deskHand"), desk), bubble = $("#deskBubble"), osd = $("#deskOsd"), talkYou = $("#talkYou"), talkIt = $("#talkIt");
let deskJob = null, deskOff = 0, idleTalk = true;
function status(state) { show("desk", state); show("nav", state); $("#navState").textContent = state === "off" ? "" : w()[state]; }
function notice(el, text, ms) { el.textContent = text; el.hidden = false; clearTimeout(el.timer); if (ms) el.timer = setTimeout(() => { el.hidden = true; }, ms); }
function putBubble(el, box, x, y) {
  const left = Math.max(8, Math.min(box.clientWidth - el.offsetWidth - 8, x)), top = y + el.offsetHeight > box.clientHeight - 8 ? y - el.offsetHeight - 58 : y;
  el.style.transform = `translate(${left}px, ${Math.max(40, top)}px)`;
}
function bubbleSay(text, brief) { if (!silent) return; $("span", bubble).textContent = text; bubble.classList.toggle("brief", !!brief); bubble.hidden = false; putBubble(bubble, desk, deskHand.x + 30, deskHand.y + 50); }
deskHand.moved = () => { if (!bubble.hidden) putBubble(bubble, desk, deskHand.x + 30, deskHand.y + 50); };
function stepSay(text) { talkIt.textContent = text; bubbleSay(text, true); }

const wins = { files: $("#winFiles"), web: $("#winWeb"), paint: $("#winPaint"), note: $("#winNote") };
function openWin(name) { for (const k in wins) wins[k].hidden = k !== name; }

let folder = "home", order = "name";
const amount = mb => { const [n, u] = mb >= 1024 ? [mb / 1024, "GB"] : mb >= 1 ? [mb, "MB"] : [mb * 1024, "KB"]; return (n >= 10 ? Math.round(n) : n.toFixed(1)).toString().replace(".", lang === "tr" ? "," : ".") + " " + u; };
function listFiles(chosen = -1) {
  const rows = [...w().files[folder]];
  if (order === "size") rows.sort((a, b) => b[1] - a[1]);
  $("#fRows").replaceChildren(...rows.map(([name, size], i) => {
    const row = document.createElement("div"), n = document.createElement("span"), s = document.createElement("span");
    row.className = "row" + (i === chosen ? " sel" : ""); n.textContent = name; s.textContent = size === "" ? "" : amount(size); row.append(n, s);
    row.addEventListener("click", () => { $$("#fRows .sel").forEach(r => r.classList.remove("sel")); row.classList.add("sel"); });
    return row;
  }));
  $$(".side button").forEach(b => b.classList.toggle("on", b.dataset.folder === folder));
}
$$(".side button").forEach(b => b.addEventListener("click", () => { folder = b.dataset.folder; listFiles(); }));
$("#fName").addEventListener("click", () => { order = "name"; listFiles(); });
$("#fSize").addEventListener("click", () => { order = "size"; listFiles(); });

function webBlank() { $("#webAddress").textContent = ""; $("#webBody").innerHTML = `<h4></h4><div class="lines"><i style="width:44%"></i><i style="width:60%"></i><i style="width:35%"></i></div>`; $("#webBody h4").textContent = w().page; }
function webResult() {
  const body = $("#webBody"); body.innerHTML = `<h4></h4><p></p><div class="days"></div><div class="lines"><i style="width:80%"></i><i style="width:92%"></i><i style="width:64%"></i></div>`;
  $("h4", body).textContent = w().city; $("p", body).textContent = w().now;
  const later = [2, 3, 4].map(n => new Date(Date.now() + n * 864e5).toLocaleDateString(lang, { weekday: "short" }));
  [...w().days, ...later].forEach((d, i) => {
    const b = document.createElement("button"); b.innerHTML = `<span></span><svg width="34" height="26" viewBox="0 0 34 26" aria-hidden="true"><circle cx="${[13, 21, 17, 13, 21][i]}" cy="10" r="7" fill="#f2b01e"/>${[1, 1, 0, 1, 1][i] ? '<path d="M8 23a5 5 0 1 1 1.500-9.800A7 7 0 0 1 22.500 12 5.500 5.500 0 1 1 25 23z" fill="#9aa7bd"/>' : ""}</svg><b></b>`;
    $("span", b).textContent = d; $("b", b).textContent = [4, 6, 8, 5, 3][i] + "°";
    b.addEventListener("click", () => { $$(".days button").forEach(o => o.classList.toggle("on", o === b)); });
    $(".days", body).append(b);
  });
}

const paper = $("#paper"), ink = paper.getContext("2d");
function wipe() { if (paper.clientWidth) { paper.width = paper.clientWidth * 2; paper.height = paper.clientHeight * 2; } ink.fillStyle = "#fff"; ink.fillRect(0, 0, paper.width, paper.height); }
wipe();
$("#paintClear").addEventListener("click", wipe);
const onPaper = (x, y) => { const r = paper.getBoundingClientRect(); return [r.left + x * r.width, r.top + y * r.height]; };
function line(from, to, colour = "#232629") { ink.strokeStyle = colour; ink.lineWidth = paper.width / 190; ink.lineCap = "round"; ink.beginPath(); ink.moveTo(from[0] * paper.width, from[1] * paper.height); ink.lineTo(to[0] * paper.width, to[1] * paper.height); ink.stroke(); }
let pen = null; // the visitor may draw as well
paper.addEventListener("pointerdown", e => { const r = paper.getBoundingClientRect(); pen = [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; paper.setPointerCapture(e.pointerId); });
paper.addEventListener("pointermove", e => { if (!pen) return; const r = paper.getBoundingClientRect(), to = [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; line(pen, to); pen = to; });
for (const kind of ["pointerup", "pointercancel"]) paper.addEventListener(kind, () => { pen = null; });
async function stroke(job, points, colour) {
  await deskHand.go(job, () => onPaper(...points[0]), 320);
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]], many = Math.max(1, Math.round(Math.hypot(b[0] - a[0], (b[1] - a[1]) * 0.6) * 46));
    for (let s = 1; s <= many; s++) {
      const at = k => [a[0] + (b[0] - a[0]) * k / many, a[1] + (b[1] - a[1]) * k / many];
      line(at(s - 1), at(s), colour); deskHand.place(...onPaper(...at(s)).map((v, j) => v - deskHand.origin()[j])); deskHand.moved();
      if (!calm.matches) await job.wait(16);
    }
  }
}
async function typeInto(job, el, text) {
  el.classList.add("typing", "on");
  try { for (const letter of text) { el.textContent += letter; await job.wait(calm.matches ? 1 : 42); } } finally { el.classList.remove("typing", "on"); }
}
async function clickOn(job, el) { stepSay(w().click); await deskHand.go(job, el); await deskHand.press(job); el.click(); }

const doing = {
  async ev(job) {
    stepSay(w().open(paintName())); await job.wait(500); openWin("paint"); wipe(); await job.wait(600);
    stepSay(w().drag);
    await stroke(job, [[.36, .86], [.36, .5], [.64, .5], [.64, .86], [.36, .86]]);
    await stroke(job, [[.32, .52], [.5, .24], [.68, .52]], "#b3261e");
    await stroke(job, [[.46, .86], [.46, .66], [.54, .66], [.54, .86]]);
    const tall = paper.width / paper.height, around = (far, turn) => [.83 + far * Math.cos(turn), .22 + far * tall * Math.sin(turn)];
    const sun = [...Array(25)].map((_, i) => around(.04, i / 12 * Math.PI));
    await stroke(job, sun, "#e08a00");
    for (const a of [0, 1, 2, 3, 4, 5, 6, 7]) await stroke(job, [around(.055, a * Math.PI / 4), around(.075, a * Math.PI / 4)], "#e08a00");
  },
  async dosya(job) {
    folder = "home"; order = "name"; listFiles();
    stepSay(w().open($("#winFiles b").textContent)); await job.wait(500); openWin("files"); stepSay(w().look); await job.wait(700);
    await clickOn(job, $("#fDown")); await job.wait(500); await clickOn(job, $("#fSize")); await job.wait(500); await clickOn(job, $("#fRows .row"));
    stepSay(w().look); await job.wait(500);
  },
  async hava(job) {
    webBlank(); stepSay(w().open($("#winWeb b").textContent)); await job.wait(500); openWin("web"); await job.wait(600);
    await clickOn(job, $("#webAddress")); stepSay(w().type); await typeInto(job, $("#webAddress"), w().query); await job.wait(300); webResult(); stepSay(w().look); await job.wait(700);
    await clickOn(job, $$(".days button")[1]); await job.wait(400);
  },
  async not(job) {
    $("#noteBody").textContent = ""; stepSay(w().open($("#winNote b").textContent)); await job.wait(500); openWin("note"); await job.wait(500);
    await clickOn(job, $("#noteBody")); stepSay(w().type); await typeInto(job, $("#noteBody"), w().noteText); await job.wait(300);
  },
};
const paintName = () => $("#winPaint b").textContent;

function deskButtons(running) {
  $("#deskCommands").replaceChildren(...Object.entries(w().ask).map(([key, text]) => {
    const b = document.createElement("button"); b.textContent = text; b.setAttribute("aria-pressed", running === key); b.addEventListener("click", () => ask(key)); return b;
  }));
  if (running) { const b = document.createElement("button"); b.className = "stop-it"; b.textContent = w().stopSay; b.addEventListener("click", () => endDesk(w().stopped)); $("#deskCommands").append(b); }
}
function endDesk(text, off) {
  deskJob?.stop(); deskJob = null; deskHand.hide(); bubble.hidden = true; clearTimeout(deskOff);
  status(off ? "off" : "listening"); notice(osd, text, 2400); talkYou.textContent = ""; talkIt.textContent = text; deskButtons();
  if (!off) sleepLater();
}
function sleepLater() { clearTimeout(deskOff); deskOff = setTimeout(() => { if (!deskJob && !pageJob) { status("off"); resetTalk(); } }, 15000); }
function resetTalk() { idleTalk = true; talkYou.textContent = ""; talkIt.textContent = lang === "tr" ? TR["hero.idle"] : EN["hero.idle"]; }
async function wake(job) {
  if (mood("desk").state === "off") { status("starting"); notice(osd, w().starting); await job.wait(1000); }
  status("listening"); notice(osd, w().listenLong, 1600);
}
function hear(job, group) { // a voice that rises and falls
  const tick = () => { if (!job.on || mood(group).state !== "hearing") return; const t = performance.now() / 1000; mood(group).level = mood("nav").level = Math.max(0, Math.min(1, 0.5 + 0.4 * Math.sin(t * 9) + 0.25 * Math.sin(t * 23))); requestAnimationFrame(tick); };
  tick();
}
async function ask(key) {
  endPage(); deskJob?.stop(); hush(); clearTimeout(deskOff);
  const job = deskJob = new Job(); idleTalk = false;
  deskHand.hide(); bubble.hidden = true; talkYou.textContent = ""; talkIt.textContent = ""; deskButtons(key);
  const box = desk.getBoundingClientRect();
  if (box.bottom > innerHeight - 20 || box.top < 56) scrollBy({ top: box.top - Math.max(64, innerHeight - box.height - 90), behavior: calm.matches ? "auto" : "smooth" });
  try {
    await wake(job); await job.wait(700);
    status("hearing"); hear(job, "desk"); osd.hidden = true;
    deskHand.place(desk.clientWidth * 0.42, desk.clientHeight * 0.4);
    for (const word of w().ask[key].split(" ")) { talkYou.textContent += (talkYou.textContent ? " " : "") + word; bubbleSay(talkYou.textContent); await job.wait(190); }
    status("thinking"); await job.wait(800);
    deskHand.show(desk.clientWidth * 0.42, desk.clientHeight * 0.4); job.driving = true; job.pushed = 0;
    await doing[key](job);
    job.driving = false; deskHand.hide();
    status("speaking"); talkIt.textContent = w().say[key]; bubbleSay(w().say[key]);
    await speak(job, key, !silent); await job.wait(400);
    bubble.hidden = true; deskJob = null; status("listening"); deskButtons(); sleepLater();
  } catch (e) { if (e !== STOP) { console.error(e); endDesk(w().stopped, true); } }
}
function toggleDesk() {
  if (mood("desk").state !== "off") { endPage(); endDesk(w().offNow, true); setTimeout(() => { if (mood("desk").state === "off" && !deskJob) resetTalk(); }, 2400); return; }
  const job = deskJob = new Job(); idleTalk = false; talkIt.textContent = w().starting;
  wake(job).then(() => { deskJob = null; talkIt.textContent = w().pick; sleepLater(); }, () => {});
}
$("#deskTux").addEventListener("click", toggleDesk);
desk.addEventListener("pointermove", e => { if (!deskJob?.driving || e.pointerType === "touch") return; deskJob.pushed += Math.hypot(e.movementX, e.movementY); if (deskJob.pushed > 30) endDesk(w().took); });
desk.addEventListener("pointerdown", () => { if (deskJob?.driving) endDesk(w().took); });
$$("[data-mode]").forEach(b => b.addEventListener("click", () => {
  silent = b.dataset.mode === "silent"; $$("[data-mode]").forEach(o => o.setAttribute("aria-pressed", o === b));
  if (silent) { hush(); if (deskJob && talkIt.textContent) bubbleSay(talkIt.textContent, mood("desk").state !== "speaking"); } else bubble.hidden = true;
}));

/* ---------- it uses this page ---------- */
const pageHand = new Hand($("#pageHand"), null), pageOsd = $("#pageOsd");
let pageJob = null, mouse = [innerWidth / 2, innerHeight / 2];
const dark = () => document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
async function pagePress(job, el) {
  const r = el.getBoundingClientRect();
  if (!el.closest(".panel") && (r.top < 90 || r.bottom > innerHeight - 90)) { notice(pageOsd, w().scroll); el.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" }); await job.wait(calm.matches ? 50 : 900); }
  notice(pageOsd, w().click); await pageHand.go(job, el, 850); await pageHand.press(job); el.click(); await job.wait(500);
}
const pageDoing = {
  async theme(job) { await pagePress(job, $("#themeBtn")); },
  async lang(job) { await pagePress(job, $("#langBtn")); },
  async perm(job) { await pagePress(job, $("#permRisky")); },
  async ubuntu(job) { await pagePress(job, $("#distroUbuntu")); },
};
function endPage(text) {
  if (!pageJob) return;
  pageJob.stop(); pageJob = null; pageHand.hide(); document.body.classList.remove("held"); status("listening"); pageButtons(); sleepLater();
  if (text) notice(pageOsd, text, 2600); else pageOsd.hidden = true;
}
async function askPage(key, label) {
  closeMenu(); endPage(); if (deskJob) endDesk(w().stopped);
  clearTimeout(deskOff);
  const job = pageJob = new Job(); job.pushed = 0; job.from = performance.now(); pageButtons(key);
  try {
    status("hearing"); hear(job, "desk"); notice(pageOsd, `“${label}”`); await job.wait(1000);
    status("thinking"); document.body.classList.add("held"); pageHand.show(...mouse); job.driving = true; job.pushed = 0; await job.wait(350);
    await pageDoing[key](job);
    job.driving = false; pageHand.hide(); document.body.classList.remove("held");
    status("speaking"); notice(pageOsd, w().pageSay[key]); await job.wait(2600);
    pageJob = null; pageOsd.hidden = true; status("listening"); pageButtons(); sleepLater();
  } catch (e) { if (e !== STOP) { console.error(e); endPage(w().stopped); } }
}
addEventListener("pointermove", e => {
  mouse = [e.clientX, e.clientY];
  if (!pageJob?.driving || e.pointerType === "touch") return;
  pageJob.pushed += Math.hypot(e.movementX, e.movementY); if (pageJob.pushed > 40) endPage(w().took);
});
addEventListener("pointerdown", e => { mouse = [e.clientX, e.clientY]; if (pageJob?.driving) endPage(w().took); });
function pageButtons(running) {
  $$("[data-page-commands]").forEach(box => box.replaceChildren(...["theme", "lang", "perm", "ubuntu"].map(key => {
    const b = document.createElement("button"), label = w().page_[key === "theme" ? (dark() ? "light" : "dark") : key];
    b.textContent = label; b.setAttribute("aria-pressed", running === key); b.addEventListener("click", () => askPage(key, label)); return b;
  })));
}
const menu = $("#navMenu"), navTux = $("#navTux");
function closeMenu() { menu.hidden = true; navTux.setAttribute("aria-expanded", "false"); }
navTux.addEventListener("click", () => { if (pageJob) return endPage(w().stopped); const open = menu.hidden; menu.hidden = !open; navTux.setAttribute("aria-expanded", open); });
addEventListener("pointerdown", e => { if (!e.target.closest?.("#navMenu, #navTux")) closeMenu(); });

/* ---------- faces ---------- */
let face = "listening", mic = null;
function setFace(state) { if (mic && state !== "hearing") micOff(); face = state; show("face", state); $("#faceSays").textContent = w().faces[state]; $$("#faceButtons button").forEach(b => b.setAttribute("aria-pressed", b.dataset.state === state)); }
function faceButtons() { $("#faceButtons").replaceChildren(...Object.keys(w().faces).map(state => { const b = document.createElement("button"); b.dataset.state = state; b.textContent = w().faces[state]; b.addEventListener("click", () => { mood("face").state = ""; setFace(state); }); return b; })); setFace(face); }
const loud = $("#loud");
(function level() { requestAnimationFrame(level); const m = mood("face"); if (m.state !== "hearing") return;
  if (mic) { mic.ear.getByteTimeDomainData(mic.data); const strength = Math.sqrt(mic.data.reduce((s, v) => s + (v - 128) ** 2, 0) / mic.data.length) / 128; m.level = Math.min(1, strength * 6); loud.value = m.level * 100; } else m.level = loud.value / 100; })();
loud.addEventListener("input", () => { if (face !== "hearing") setFace("hearing"); });
function micOff() { mic?.stream.getTracks().forEach(t => t.stop()); mic?.audio.close(); mic = null; $("#micBtn").textContent = lang === "tr" ? TR["faces.mic"] : EN["faces.mic"]; }
$("#micBtn").addEventListener("click", async () => {
  if (mic) { micOff(); return; }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true }), audio = new AudioContext(), ear = audio.createAnalyser(); ear.fftSize = 512; audio.createMediaStreamSource(stream).connect(ear);
    mic = { stream, audio, ear, data: new Uint8Array(ear.fftSize) }; setFace("hearing"); $("#micBtn").textContent = w().micOn;
  } catch { $("#micNote").textContent = w().micNo; }
});

/* ---------- silent mode ---------- */
const arena = $("#arena"), arenaBubble = $("#arenaBubble");
let arenaAt = [60, 90], arenaJob = null;
function arenaPut() { putBubble(arenaBubble, arena, arenaAt[0] + 18, arenaAt[1] + 22); }
async function chat() {
  if (arenaJob) return;
  const job = arenaJob = new Job(); $("#arenaHint").hidden = true; arenaBubble.hidden = false;
  try {
    for (;;) for (const [i, [text, brief]] of w().chat.entries()) {
      $("span", arenaBubble).textContent = text; arenaBubble.classList.toggle("brief", !!brief); show("arena", brief ? "thinking" : i === 0 || i === 4 ? "hearing" : "listening"); mood("arena").level = 0.6; arenaPut();
      await job.wait(brief ? 1100 : 2300);
    }
  } catch (e) { if (e !== STOP) throw e; }
}
function chatEnd() { arenaJob?.stop(); arenaJob = null; arenaBubble.hidden = true; $("#arenaHint").hidden = false; }
arena.addEventListener("pointermove", e => { const r = arena.getBoundingClientRect(); arenaAt = [e.clientX - r.left, e.clientY - r.top]; if (!arenaBubble.hidden) arenaPut(); chat(); });
arena.addEventListener("pointerdown", e => { const r = arena.getBoundingClientRect(); arenaAt = [e.clientX - r.left, e.clientY - r.top]; chat(); });
arena.addEventListener("focus", () => { chat(); });
arena.addEventListener("pointerleave", e => { if (e.pointerType !== "touch") chatEnd(); });
arena.addEventListener("blur", chatEnd);
$("#sampleBtn").addEventListener("click", async () => {
  if (deskJob) endDesk(w().stopped);
  hush(); chatEnd(); const job = arenaJob = new Job(); arenaBubble.hidden = false; $("#arenaHint").hidden = true; arenaBubble.classList.remove("brief"); $("span", arenaBubble).textContent = w().say.ornek; show("arena", "speaking"); arenaAt = [arena.clientWidth / 2 - 180, arena.clientHeight / 2 - 60]; arenaPut();
  try { await speak(job, "ornek", true); show("arena", "listening"); await job.wait(800); chatEnd(); } catch (e) { if (e !== STOP) throw e; }
});

/* ---------- place and keys ---------- */
$$("#places button").forEach(b => b.addEventListener("click", () => {
  $$("#places button").forEach(o => o.setAttribute("aria-pressed", o === b));
  for (const bar of [$("#strip"), desk]) {
    const tux = $(".b-tux", bar), x = tux.getBoundingClientRect().left; bar.dataset.place = b.dataset.place;
    if (!calm.matches) tux.animate([{ transform: `translateX(${x - tux.getBoundingClientRect().left}px)` }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.3,1.3,.5,1)" });
  }
  show("strip", "listening");
}));
let shortcut = { ctrlKey: true, altKey: true, metaKey: false, shiftKey: false, code: "KeyO", label: "O" }, recording = false;
const keysBtn = $("#keysBtn"), keysNote = $("#keysNote");
const names = k => [k.ctrlKey && "Ctrl", k.altKey && "Alt", k.metaKey && "Super", k.shiftKey && "Shift", k.label].filter(Boolean);
function drawKeys() { keysBtn.classList.remove("waiting"); keysBtn.replaceChildren(...names(shortcut).map(n => { const k = document.createElement("kbd"); k.textContent = n; return k; })); }
function endKeys(text) { recording = false; drawKeys(); keysNote.textContent = text; }
keysBtn.addEventListener("click", () => { recording = true; keysBtn.classList.add("waiting"); keysBtn.textContent = w().press; keysNote.textContent = w().needMod; });
keysBtn.addEventListener("blur", () => { if (recording) endKeys(w().keyKept); });
addEventListener("keydown", e => {
  if (recording) {
    if (e.key === "Tab") return;
    e.preventDefault();
    if (e.key === "Escape") return endKeys(w().keyKept);
    if (/^(Control|Alt|Shift|Meta|AltGraph|OS)/.test(e.key)) return;
    if (!e.ctrlKey && !e.altKey && !e.metaKey) return;
    shortcut = { ctrlKey: e.ctrlKey, altKey: e.altKey, metaKey: e.metaKey, shiftKey: e.shiftKey, code: e.code, label: /^Key|^Digit/.test(e.code) ? e.code.slice(-1) : e.code === "Space" ? "Space" : e.key };
    return endKeys(w().keySet);
  }
  if (e.key === "Escape") { closeMenu(); if (pageJob) endPage(w().stopped); else if (deskJob) endDesk(w().stopped); return; }
  if (!e.repeat && e.code === shortcut.code && ["ctrlKey", "altKey", "metaKey", "shiftKey"].every(k => e[k] === shortcut[k])) {
    e.preventDefault(); toggleDesk(); const r = desk.getBoundingClientRect();
    if (r.bottom < 100 || r.top > innerHeight - 100) notice(pageOsd, mood("desk").state === "off" ? w().offNow : w().listenLong, 2000);
  }
});

/* ---------- permission ---------- */
let permApp = "plain";
const gtk = $("#gtk"), verdict = $("#permVerdict");
function askPermission() {
  const p = w().perm; verdict.textContent = "";
  if (permApp === "never") { gtk.className = "gtk none"; gtk.textContent = p.never; return; }
  const name = p.app[permApp], put = s => s.replaceAll("{app}", name);
  gtk.className = "gtk"; gtk.innerHTML = `<div class="head" id="gtkTitle"></div><div class="body"></div><div class="buttons"></div>`;
  $(".head", gtk).textContent = p.title;
  const lines = [p.q, p[permApp], ...(permApp === "plain" ? [p.all] : []), p.always, p.look];
  $(".body", gtk).append(...lines.map((text, i) => { const line = document.createElement(i ? "span" : "b"); line.textContent = put(text); return line; }));
  p.b.slice(0, permApp === "risky" ? 3 : 4).forEach((text, i) => {
    const b = document.createElement("button"); b.textContent = text; b.disabled = i > 0;
    if (i) setTimeout(() => { b.disabled = false; }, 800); // as in SkyTux: a click meant for something else must not answer
    b.addEventListener("click", e => { if (!e.isTrusted) return; verdict.textContent = p.done[i]; gtk.className = "gtk none"; gtk.replaceChildren(againButton()); $("button", gtk).focus({ preventScroll: true }); });
    $(".buttons", gtk).append(b);
  });
}
function againButton() { const b = document.createElement("button"); b.className = "quiet"; b.style.margin = 0; b.textContent = lang === "tr" ? "Yeniden sor" : "Ask again"; b.addEventListener("click", askPermission); return b; }
$$("#permApps button").forEach(b => b.addEventListener("click", () => { permApp = b.dataset.app; $$("#permApps button").forEach(o => o.setAttribute("aria-pressed", o === b)); askPermission(); }));
$("#permVoice").addEventListener("click", () => { if (permApp !== "never" && !$(".buttons", gtk)) askPermission(); verdict.textContent = permApp === "never" ? w().perm.heardNever : w().perm.heard; });

/* ---------- what leaves the computer ---------- */
const map = $("#map"), packet = $("#packet"), says = $("#flowSays");
let flowJob = null;
async function flow(key) {
  flowJob?.stop(); const job = flowJob = new Job(), f = w().flow[key];
  $$("#flowButtons button").forEach(b => b.setAttribute("aria-pressed", b.dataset.key === key)); $$(".stop.lit").forEach(s => s.classList.remove("lit"));
  packet.getAnimations().forEach(a => a.cancel()); packet.textContent = f.p; packet.hidden = false; packet.style.opacity = 1;
  const at = name => { const s = $(`[data-stop="${name}"]`); return `translate(${s.offsetLeft + s.offsetWidth / 2 - packet.offsetWidth / 2}px, ${s.offsetTop - packet.offsetHeight / 2}px)`; };
  try {
    let last = null;
    for (const [name, text] of Object.entries(f.t)) {
      if (last && !calm.matches) packet.animate([{ transform: at(last) }, { transform: at(name) }], { duration: 750, easing: "ease-in-out" });
      packet.style.transform = at(name); if (last) await job.wait(700);
      $$(".stop.lit").forEach(s => s.classList.remove("lit")); $(`[data-stop="${name}"]`).classList.add("lit"); says.textContent = text;
      if (name === "stt") packet.textContent = key === "you" ? f.p.replace(/[“”]/g, "") : f.p;
      if (name === "tts") packet.textContent = "♪";
      packet.style.transform = at(name); last = name; await job.wait(700 + text.length * 34);
    }
    if (key === "key") { packet.style.opacity = 0; }
  } catch (e) { if (e !== STOP) throw e; }
}
function flowButtons() { flowJob?.stop(); packet.hidden = true; says.textContent = ""; $$(".stop.lit").forEach(s => s.classList.remove("lit"));
  $("#flowButtons").replaceChildren(...Object.entries(w().flow).map(([key, f]) => { const b = document.createElement("button"); b.dataset.key = key; b.textContent = f.b; b.setAttribute("aria-pressed", "false"); b.addEventListener("click", () => flow(key)); return b; })); }

/* ---------- languages ---------- */
let tongue = null;
function tongues() {
  $("#langList").replaceChildren(...LANGUAGES.map(l => { const b = document.createElement("button"); b.lang = l.code; b.textContent = l.name; b.setAttribute("aria-pressed", l.code === tongue); b.addEventListener("click", () => { tongue = l.code; $$("#langList button").forEach(o => o.setAttribute("aria-pressed", o === b)); $("#langSays").textContent = w().lang(l); }); return b; }));
  $("#langSays").textContent = w().lang(LANGUAGES.find(l => l.code === tongue));
}

/* ---------- installation ---------- */
const LATEST = "https://github.com/abdullahnil/okaytux/releases/latest/download/okaytux";
const COMMANDS = {
  fedora: `sudo dnf install ${LATEST}.rpm`,
  ubuntu: `wget -O okaytux.deb ${LATEST}.deb\nsudo apt install ./okaytux.deb`,
  arch: `curl -LO ${LATEST}.pkg.tar.zst\nsudo pacman -U okaytux.pkg.tar.zst`,
};
const REMOVAL = { fedora: "sudo dnf remove okaytux", ubuntu: "sudo apt remove okaytux", arch: "sudo pacman -R okaytux" };
function distro(name) { $$("[data-distro]").forEach(b => b.setAttribute("aria-pressed", b.dataset.distro === name)); $("#commands").textContent = COMMANDS[name]; $("#removal").textContent = REMOVAL[name]; }
$$("[data-distro]").forEach(b => b.addEventListener("click", () => distro(b.dataset.distro)));
distro("fedora");
$("#copyBtn").addEventListener("click", async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText($("#commands").textContent); b.textContent = w().copied; } catch { b.textContent = w().copyNo; } setTimeout(() => { b.textContent = w().copy; }, 1800); });

/* ---------- language, theme, clock ---------- */
function speakLanguage() {
  const dict = lang === "tr" ? TR : EN;
  document.documentElement.lang = lang; document.title = w().title;
  $$("[data-i18n]").forEach(e => { e.innerHTML = dict[e.dataset.i18n] ?? TR[e.dataset.i18n]; });
  $$("[data-i18n-aria]").forEach(e => e.setAttribute("aria-label", lang === "tr" ? TR_ARIA[e.dataset.i18nAria] : EN[e.dataset.i18nAria] ?? TR_ARIA[e.dataset.i18nAria]));
  $$("[data-shot]").forEach(e => { e.src = e.dataset.shot + (lang === "tr" ? ".tr.png" : ".png"); });
  $("#langBtn").textContent = lang === "tr" ? "EN" : "TR"; $("#langBtn").setAttribute("aria-label", lang === "tr" ? "Switch to English" : "Türkçeye geç"); $("#themeBtn").setAttribute("aria-label", w().theme);
  if (mic) $("#micBtn").textContent = w().micOn;
  listFiles(); webBlank(); deskButtons(); pageButtons(); faceButtons(); chatEnd(); drawKeys(); askPermission(); flowButtons(); tongue ??= lang; tongues(); clock();
}
$("#langBtn").addEventListener("click", () => {
  if (deskJob) endDesk("", true); hush();
  lang = lang === "tr" ? "en" : "tr"; store.set("lang", lang); speakLanguage(); $("#navState").textContent = mood("nav").state === "off" ? "" : w()[mood("nav").state]; osd.hidden = true;
});
$("#themeBtn").addEventListener("click", () => { const to = dark() ? "light" : "dark"; document.documentElement.dataset.theme = to; store.set("theme", to); if (!pageJob) pageButtons(); });
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => pageButtons());
function clock() { const text = new Date().toLocaleString(lang === "tr" ? "tr-TR" : "en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }).replace(",", ""); $("#clock").textContent = text; $("[data-clock]").textContent = text; }
setInterval(clock, 20000);
speakLanguage();
show("strip", "listening");
})();
