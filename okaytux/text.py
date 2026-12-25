"""The window's words. English is the key."""
import os

TR = {
    "Talk": "Konuş",
    "Settings": "Ayarlar",
    "Welcome": "Hoş geldin",
    "Talk with your computer": "Bilgisayarınla konuş",
    "Click the button in the top bar and just speak. Claude does it in your windows and answers aloud.":
        "Üst bardaki düğmeye bas ve konuş. Claude işi pencerelerinde yapar, sonucu sesli söyler.",
    "This assistant sets everything up in a few minutes.": "Bu sihirbaz her şeyi birkaç dakikada hazırlar.",
    "Get started": "Başlayalım",
    "Continue": "Devam et",
    "What you need": "Gerekenler",
    "Checked again by itself while this page is open.": "Bu sayfa açıkken kendiliğinden yeniden denetlenir.",
    "SkyTux extension": "SkyTux eklentisi",
    "Version {n} is running": "{n} sürümü çalışıyor",
    "This desktop is not supported": "Bu masaüstü desteklenmiyor",
    "Sound": "Ses",
    "PipeWire is there": "PipeWire hazır",
    "Install the package pipewire-utils (Fedora), pipewire-bin (Ubuntu) or pipewire-audio (Arch)":
        "pipewire-utils (Fedora), pipewire-bin (Ubuntu) ya da pipewire-audio (Arch) paketini kur",
    "Installed": "Kurulu",
    "Not installed": "Kurulu değil",
    "How to install": "Nasıl kurulur",
    "Claude account": "Claude hesabı",
    "Signed in with claude.ai": "claude.ai ile giriş yapılmış",
    "Dictation needs a claude.ai account. Run “claude” in a terminal and sign in there":
        "Dikte için claude.ai hesabı gerekir. Terminalde “claude” çalıştırıp giriş yap",
    "By Yusuf Yontürk, included in this app": "Yusuf Yontürk'ün projesi, uygulamayla birlikte gelir",
    "Packages are missing": "Eksik paketler var",
    "Install": "Kur",
    "Another version than the included one is installed": "Uygulamadakinden farklı bir sürümü kurulu",
    "Replace": "Değiştir",
    "Switched off": "Kapalı",
    "GNOME loads it when you log in the next time": "GNOME bunu bir sonraki oturum açışında yükler",
    "Language and voice": "Dil ve ses",
    "What you speak, and what Claude answers in.": "Senin konuştuğun ve Claude'un yanıt verdiği dil.",
    "Language": "Dil",
    "Silent mode": "Sessiz mod",
    "Replies appear as text on the screen": "Yanıtlar ekranda yazı olarak çıkar",
    "Show the text too": "Yazıyı da göster",
    "What you said, what Claude is doing and its reply, next to the pointer":
        "Söylediğin, Claude'un yaptığı ve yanıtı imlecin yanında çıkar",
    "There is no free voice for this language yet, so replies appear on the screen":
        "Bu dil için henüz ücretsiz ses yok, yanıtlar ekranda çıkar",
    "Top bar": "Üst bar",
    "Place of the penguin": "Penguenin yeri",
    "Far left": "En sol",
    "Left": "Sol",
    "Right": "Sağ",
    "Far right": "En sağ",
    "Voice: {name} · licence {licence}": "Ses: {name} · lisans {licence}",
    "not for commercial use": "ticari kullanım dışında",
    "Microphone": "Mikrofon",
    "Default": "Varsayılan",
    "With a Bluetooth headset, music sounds worse while its microphone is on.":
        "Bluetooth kulaklıkta mikrofon açıkken müzik kalitesi düşer.",
    "Test": "Dene",
    "Stop": "Durdur",
    "Test the microphone": "Mikrofonu dene",
    "Nothing is recorded or sent": "Hiçbir şey kaydedilmez ya da gönderilmez",
    "Download": "İndirme",
    "Every model file is checked after the download.": "İndirilen her model dosyası doğrulanır.",
    "Speech software": "Ses yazılımı",
    "Speech detection": "Konuşma algılama",
    "Voice": "Ses",
    "Finds speech on your computer, so the rest of the room is not sent":
        "Konuşmayı bilgisayarında ayırt eder, odanın geri kalanı gönderilmez",
    "Ready": "Hazır",
    "Waiting": "Bekliyor",
    "Installing…": "Kuruluyor…",
    "Try again": "Yeniden dene",
    "Hear the voice": "Sesi dinle",
    "Hello! I am ready. What shall we do?": "Merhaba! Ben hazırım. Ne yapalım?",
    "Your permission": "Senin iznin",
    "Claude Code asks once whether it may work in the assistant's own, empty folder. Choose “Yes, I trust this folder”.":
        "Claude Code, asistana ait boş bir klasörde çalışıp çalışamayacağını bir kez sorar. "
        "“Yes, I trust this folder” seçeneğini seç.",
    "Open the question": "Soruyu aç",
    "Permission given": "İzin verildi",
    "No terminal was found. Run this in one: okaytux trust":
        "Terminal bulunamadı. Bir terminalde şunu çalıştır: okaytux trust",
    "Good to know": "Bilmen gerekenler",
    "Only SkyTux's four tools: no files, no terminal, no browser extension":
        "Yalnızca SkyTux'ın dört aracını kullanır; dosya, terminal ve tarayıcı eklentisi yok",
    "SkyTux asks you before each application you have not allowed, and only a click counts":
        "SkyTux izin vermediğin her uygulama için sana sorar ve yalnızca tıklaman geçerlidir",
    "Claude can make mistakes, so keep an eye on what it does":
        "Claude hata yapabilir, ne yaptığına göz kulak ol",
    "Whoever is heard can give commands, so switch it off when you do not need it":
        "Sesi duyulan herkes komut verebilir, işin bitince kapat",
    "Speech goes to Anthropic to become text": "Konuşma, yazıya çevrilmek için Anthropic'e gider",
    "All set": "Hazırsın",
    "Click the penguin in the top bar and say:": "Üst bardaki penguene tıkla ve de ki:",
    "Log out and in once, so that GNOME loads the extensions. Then click the penguin in the top bar and say:":
        "GNOME eklentileri yüklesin diye oturumu bir kez kapatıp aç. Sonra üst bardaki penguene tıkla ve de ki:",
    "“Open the file manager.”": "“Dosya yöneticisini aç.”",
    "“Search for the weather in the browser.”": "“Tarayıcıda hava durumunu ara.”",
    "“Draw a circle in the drawing program.”": "“Çizim programında bir daire çiz.”",
    "Log out…": "Oturumu kapat…",
    "Finish": "Bitir",
    "Off": "Kapalı",
    "Click to talk": "Konuşmak için tıkla",
    "Click to talk, or press {keys}": "Konuşmak için tıkla ya da {keys} tuşlarına bas",
    "Keyboard shortcut": "Klavye kısayolu",
    "None": "Yok",
    "Starts and stops the listening from anywhere": "Dinlemeyi her yerden başlatır ve durdurur",
    "Something else uses these keys. Choose others": "Bu tuşları başka bir şey kullanıyor. Başkalarını seç",
    "Press the new shortcut": "Yeni kısayola bas",
    "Ctrl, Alt or Super together with another key. Backspace switches it off.":
        "Ctrl, Alt ya da Super ile birlikte bir tuş. Geri silme tuşu kısayolu kapatır.",
    "Cancel": "Vazgeç",
    "Something else uses {keys}": "{keys} başka bir şey tarafından kullanılıyor",
    "Starting…": "Başlıyor…",
    "Listening": "Dinliyor",
    "Just speak": "Konuşman yeterli",
    "Hearing you": "Seni duyuyor",
    "Working": "Çalışıyor",
    "Say “stop” to interrupt": "Durdurmak için “dur” de",
    "Speaking": "Konuşuyor",
    "Click to end": "Bitirmek için tıkla",
    "GNOME has not loaded the button yet. Log out and in once.":
        "GNOME düğmeyi henüz yüklemedi. Oturumu bir kez kapatıp aç.",
    "The button in the top bar is switched off.": "Üst bardaki düğme kapalı.",
    "Switch on": "Aç",
    "Things to try": "Deneyebileceklerin",
    "Speech": "Konuşma",
    "Pause that ends a sentence": "Cümleyi bitiren sessizlik",
    "Seconds. Longer if you are cut off, shorter for quicker answers":
        "Saniye. Sözün kesiliyorsa artır, hızlı yanıt için azalt",
    "Claude": "Claude",
    "Model": "Model",
    "Larger models are smarter, slower and use more of your limit.":
        "Büyük modeller daha akıllı ama daha yavaştır, kotanı da daha çok harcar.",
    "Haiku: fastest": "Haiku: en hızlı",
    "Sonnet: balanced": "Sonnet: dengeli",
    "Opus: smartest": "Opus: en akıllı",
    "Switch off by itself": "Kendiliğinden kapansın",
    "Minutes without speech; 0 means never": "Konuşulmayan dakika; 0 hiçbir zaman",
    "Setup": "Kurulum",
    "Updates": "Güncellemeler",
    "Look for updates": "Güncellemeleri denetle",
    "Asks GitHub once a day. Nothing is installed without you": "Günde bir kez GitHub'a sorar. Sen onaylamadan bir şey kurulmaz",
    "This is OkayTux {version}": "Kurulu sürüm: OkayTux {version}",
    "Look now": "Şimdi bak",
    "OkayTux {version} is available": "OkayTux {version} çıktı",
    "OkayTux {version} is the newest version": "OkayTux güncel ({version})",
    "GitHub could not be asked for a newer version": "Yeni sürüm denetlenemedi, GitHub'a ulaşılamadı",
    "Update": "Güncelle",
    "Later": "Sonra",
    "What is new": "Yenilikler",
    "You have {version}. Your settings stay. The system asks for your password.":
        "Sende {version} var. Ayarların korunur. Sistem parolanı sorar.",
    "This copy was installed from the source code. Run “git pull” and “./install.sh” in its folder.":
        "Bu kopya kaynak koddan kurulmuş. Klasöründe “git pull” ve “./install.sh” komutlarını çalıştır.",
    "Updating OkayTux": "OkayTux güncelleniyor",
    "Close": "Kapat",
    "Log out and in once to use OkayTux {version}": "OkayTux {version} için oturumunu bir kez kapatıp aç",
    "OkayTux {version} is installed": "OkayTux {version} kuruldu",
    "Log out and in once, so that the penguin in the top bar is the new one too.":
        "Üst bardaki penguenin de yenilenmesi için oturumunu bir kez kapatıp aç.",
    "The update did not work": "Güncelleme olmadı",
    "Run the setup assistant again": "Kurulum sihirbazını yeniden çalıştır",
    "Language, microphone and pause change the next time you switch it on.":
        "Dil, mikrofon ve sessizlik süresi bir sonraki açılışta değişir.",
    "OkayTux sees and uses your windows through SkyTux, a project by Yusuf Yontürk. It includes a copy with small changes.":
        "OkayTux, pencerelerini Yusuf Yontürk'ün SkyTux projesi sayesinde görür ve kullanır. İçinde SkyTux'ın küçük "
        "değişiklikler yapılmış bir kopyası vardır.",
    "OkayTux is independent. The author of SkyTux and Anthropic are not responsible for it.":
        "OkayTux bağımsız bir projedir. SkyTux'ın geliştiricisi ve Anthropic bu uygulamadan sorumlu değildir.",
    "SkyTux on GitHub": "GitHub'da SkyTux",
    "Seeing and using windows: SkyTux": "Pencereleri görme ve kullanma: SkyTux",
    "Contributors": "Katkıda bulunanlar",
    "Hearing and speaking": "Duyma ve konuşma",
    "The voice could not be downloaded": "Ses indirilemedi",
    "About OkayTux": "OkayTux Hakkında",
    "Talk with Claude Code about your desktop": "Masaüstünü Claude Code ile konuşarak kullan",
    "What may Claude use?": "Claude neleri kullanabilsin?",
    "SkyTux asks you when Claude needs an application for the first time. You can answer some of these questions now, or change nothing here.":
        "Claude bir uygulamaya ilk kez ihtiyaç duyduğunda SkyTux sana sorar. İstersen bazılarını şimdiden yanıtlayabilir, "
        "istersen burada hiçbir şeyi değiştirmeyebilirsin.",
    "Do not ask about ordinary applications": "Sıradan uygulamalarda sorma",
    "Browser, music, office and so on. Claude can do there whatever you can, also on websites where you are signed in":
        "Tarayıcı, müzik, ofis gibi. Claude oralarda senin yapabildiğin her şeyi yapabilir; oturumunun açık olduğu siteler dahil",
    "Dangerous applications": "Tehlikeli uygulamalar",
    "Best left off: SkyTux then asks when one is needed, and you see what for. If you allow one here, a misunderstanding, a voice from a video or a text on a web page can be enough to do lasting damage.":
        "Kapalı kalmaları en iyisi: gerektiğinde SkyTux sorar, sen de ne için istendiğini görürsün. Burada izin verirsen "
        "bir yanlış anlama, videodan gelen bir ses ya da web sayfasındaki bir yazı kalıcı zarar vermeye yetebilir.",
    "Terminals": "Terminaller",
    "Runs any command as you": "Senin adına her komutu çalıştırır",
    "In {app}, Claude can run any command as you. It could delete all your files, install programs, or send your passwords and private files to someone.":
        "Claude {app} içinde senin adına her komutu çalıştırabilir. Bütün dosyalarını silebilir, program kurabilir, "
        "parolalarını ve özel dosyalarını başkasına gönderebilir.",
    "File managers": "Dosya yöneticileri",
    "Can delete all your files and start programs": "Bütün dosyalarını silebilir, program başlatabilir",
    "In {app}, Claude can open, move and delete all your files, and start programs.":
        "Claude {app} içinde bütün dosyalarını açabilir, taşıyabilir, silebilir ve program başlatabilir.",
    "Code editors": "Kod düzenleyicileri",
    "Have a terminal inside, so they can do all that a terminal can":
        "İçlerinde terminal vardır, terminalin yapabildiği her şeyi yapabilirler",
    "{app} can run code and commands as you. Claude could delete all your files, install programs, or send your passwords and private files to someone.":
        "{app} senin adına kod ve komut çalıştırabilir. Claude bütün dosyalarını silebilir, program kurabilir, parolalarını "
        "ve özel dosyalarını başkasına gönderebilir.",
    "System settings and tools": "Sistem ayarları ve araçları",
    "Can break the system or lock you out": "Sistemi bozabilir ya da seni bilgisayarına giremez hale getirebilir",
    "In {app}, Claude can change how your computer works. It could remove programs, switch off protection, erase a disk or lock you out.":
        "Claude {app} içinde bilgisayarının çalışmasını değiştirebilir. Program kaldırabilir, korumaları kapatabilir, disk "
        "silebilir ya da seni bilgisayarına giremez hale getirebilir.",
    "Permissions": "İzinler",
    "SkyTux in Claude Code uses the same list. It asks again about what you take back the next time it starts.":
        "Claude Code'daki SkyTux da aynı listeyi kullanır. Geri aldığın izinler bir sonraki açılışta yeniden sorulur.",
    "Other allowed applications": "İzin verilen diğer uygulamalar",
    "{n} allowed": "{n} izinli",
    "Take back": "Geri al",
    "Allow {app} for good?": "{app} için kalıcı izin verilsin mi?",
    "SkyTux will not ask about it again, and there is no undo for what Claude does there.":
        "SkyTux bunu bir daha sormaz ve Claude'un orada yaptıkları geri alınamaz.",
    "Keep asking": "Sormaya devam et",
    "Allow anyway": "Yine de izin ver",
}

_turkish = (os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES")
            or os.environ.get("LANG") or "").startswith("tr")


def use(language):
    """The window speaks the language the user does, when it can."""
    global _turkish
    _turkish = language == "tr"


def _(text):
    return TR.get(text, text) if _turkish else text
