<p align="center">
  <img src="icon.png" width="128" alt="Control Elsayed">
</p>

<h1 align="center">Control Elsayed</h1>

<p align="center">
  شغّل موبايل الأندرويد من كيبورد وماوس الكمبيوتر<br>
  <em>Run your Android phone from the PC keyboard and mouse</em>
</p>

<p align="center">
  <img src="screenshot-main.png" alt="Control Elsayed window" width="820">
</p>

---

## بالعربي

### البرنامج بيعمل إيه؟

**Control Elsayed** بيفتح شاشة الموبايل جوه نافذة على الكمبيوتر، وتتحكم فيها بالكيبورد والماوس عادي:

- شاشة الموبايل بتظهر لحظيًا (فيديو H.264 بيتفك على الكمبيوتر بـ PyAV وبيترسم بـ pygame).
- الكيبورد والماوس بيتحولوا لمسات حقيقية على الموبايل.
- **وضع اللعب (F1):** الماوس بيتقفل والمؤشر بيحرّك كاميرا اللعبة، و W A S D بيحرّكوا جويستيك على الشاشة.
- **وضع التعديل (F2):** تحدد مكان الجويستيك وأزرار اللعب بإيدك على صورة الموبايل، والإعدادات بتتحفظ في `keymap.json` وتفضل موجودة في المرات الجاية.
- كل حاجة بتمشي على كابل USB. مفيش روت، ومفيش حاجة بتتعمل على الموبايل نفسه غير ملف سيرفر بيتبعت مؤقتًا.

### المتطلبات

| المطلوب | التفاصيل |
| --- | --- |
| ويندوز | 10 أو 11 |
| Python | 3.10 أو أحدث، وفعّل **Add python.exe to PATH** وقت التنصيب |
| كابل USB | كابل بيانات، مش كابل شحن بس |
| الموبايل | أندرويد 5.0 أو أحدث، وفيه **خيارات المطور** |
| `adb.exe` | من Android Platform Tools، بيتحط جنب `control_elsayed.py` |
| `scrcpy-server` | الإصدار **3.3.1** بالظبط، بيتحط جنب `control_elsayed.py` |

الملفين `adb.exe` و `scrcpy-server` مش مرفوعين في الريبو (ملفات جاهزة من مشاريع تانية). طريقة جلبهم في الخطوات تحت.

### التشغيل خطوة بخطوة

1. **نزّل Python** من [python.org](https://www.python.org/downloads/) وشغّل الملف، وأول شاشة فيها علم **Add python.exe to PATH** علّم عليه قبل ما تضغط Install.
2. **نزّل Platform Tools** من [developer.android.com/tools/releases/platform-tools](https://developer.android.com/tools/releases/platform-tools)، فك الضغط، وخد `adb.exe` ومعاه `AdbWinApi.dll` و `AdbWinUsbApi.dll` وحطهم جنب `control_elsayed.py`.
3. **نزّل scrcpy-server 3.3.1** من صفحة إصدارات scrcpy: [github.com/Genymobile/scrcpy/releases/tag/v3.3.1](https://github.com/Genymobile/scrcpy/releases/tag/v3.3.1) — نزّل ملف `scrcpy-server-v3.3.1` وغيّر اسمه لـ `scrcpy-server` (من غير أي امتداد) وحطه جنب البرنامج.
4. **على الموبايل:** الإعدادات → حول الهاتف → اضغط على **رقم الإصدار** سبع مرات → ارجع → **خيارات المطور** → فعّل **تصحيح USB** (USB debugging).
5. **وصّل الكابل**، ولو ظهرت رسالة على الموبايل **Allow USB debugging** اضغط Allow (وعلّم على Always allow من نفس الشبكة).
6. **شغّل `run.bat`** — أول مرة بينزّل `av` و `pygame-ce` و `numpy`، وبعدها بيفتح البرنامج.
7. أول ما النافذة تفتح: **F2** وحدد أماكن الأزرار على شاشة الموبايل، وبعدها **F1** وابدأ.

### الأزرار

| الزر | بيعمل إيه |
| --- | --- |
| `W` `A` `S` `D` | تحريك الجويستيك (أربع اتجاهات، وأكتر من زرار مع بعض = اتجاه مائل) |
| حركة الماوس في وضع اللعب | تحريك الكاميرا (look) |
| عجلة الماوس في وضع اللعب | زيادة/تقليل حساسية الكاميرا |
| كليك شمال | لمسة في مكان المؤشر، أو الزر `mouse1` لو مظبوط في وضع اللعب |
| `F1` | تشغيل / إيقاف وضع اللعب (قفل الماوس) |
| `F2` | تشغيل / إيقاف وضع التعديل |
| `F11` | ملء الشاشة |
| `Esc` | خروج من وضع اللعب، أو زر الرجوع في الموبايل لو مش في وضع اللعب |
| `F3` | في وضع التعديل: تحديد مكان الجويستيك عند مؤشر الماوس |
| `F4` | في وضع التعديل: تحديد مكان نقطة الكاميرا (look) |
| `Delete` | في وضع التعديل: مسح الزر اللي تحت المؤشر |
| أي حرف أو رقم | في وضع التعديل: بتحفظه كزر في مكان المؤشر |
| كليك يمين / وسط | في وضع التعديل: بيتحفظوا كـ `mouse2` و `mouse3` |

### وضع التعديل (F2)

اضغط **F2**، هتلاقي دواير صفراء على الشاشة: `WASD` (الجويستيك) و `LOOK` (نقطة الكاميرا) والأزرار اللي حفظتها. حرّك الماوس على المكان اللي عايزه في صورة الموبايل واضغط:
- أي حرف/رقم → يتحفظ كزر في المكان ده.
- كليك شمال/يمين/وسط → `mouse1` / `mouse2` / `mouse3`.
- `F3` / `F4` → مكان الجويستيك / نقطة الكاميرا.
- `Delete` → مسح الزر.

كل تعديل بيتحفظ فورًا في `keymap.json`، ومش محتاج تعيد تشغيل البرنامج.

### إعدادات `keymap.json`

```json
{
  "joystick": [0.18, 0.72],
  "radius": 0.09,
  "look": [0.65, 0.45],
  "sensitivity": 1.0,
  "buttons": {
    "mouse1": [0.85, 0.75],
    "space": [0.88, 0.55]
  }
}
```

كل الأرقام نسب من حجم الشاشة (0 إلى 1): `[0.85, 0.75]` يعني 85% من العرض و75% من الطول. `radius` هو نصف قطر حركة الجويستيك، و `sensitivity` سرعة الكاميرا. الملف اللي في الريبو مجرد مثال جاهز، عدّله براحتك أو امسحه واعمل واحد جديد بـ F2.

### مشاكل شائعة

| المشكلة | الحل |
| --- | --- |
| `adb فشل` | الكابل مش كابل بيانات، أو تصحيح USB مقفول، أو رسالة Allow على الموبايل لسه متمادتش عليها |
| `ملف scrcpy-server مش موجود` | نزّل الإصدار 3.3.1 وغيّر اسمه لـ `scrcpy-server` بالظبط وحطه جنب `control_elsayed.py` |
| `معرفتش أوصل للموبايل` | قفل الشاشة أو البرنامج على الموبايل بيمنع تشغيل السيرفر؛ افتح الشاشة وجرب تاني، وشوف رسالة الخطأ اللي فوق |
| النافذة فاضية أو الفيديو بيهنج | قلّل `MAX_SIZE` أو `FPS` أو `BITRATE` من أول `control_elsayed.py` وجرب تاني |
| الصورة مقلوبة أو مقصوصة | البرنامج بيقرا مقاس الشاشة من الفيديو؛ لو الموبايل اتلف وهو شغال اقفل البرنامج وافتحه تاني |
| الصوت مش شغال | الصوت مش مدعوم في النسخة دي (الفيديو بس) |

### الصور

| الصورة | إيه اللي فيها |
| --- | --- |
| `screenshot-main.png` | نافذة البرنامج وهي شغالة |
| `screenshot-edit-mode.png` | وضع التعديل F2 والدواير على الشاشة |
| `setup-diagram.png` | طريقة التوصيل: الكمبيوتر ← USB ← الموبايل |
| `icon.png` و `icon.ico` | أيقونة البرنامج |

> **ملاحظة أمانة:** الصورتين اللي فيه شاشة موبايل هي **رندر لنافذة البرنامج بنفس كود الرسم**، بس بصورة موبايل تجريبية (محاكاة) لأن التصوير محتاج موبايل متوصل بالكابل. اللي فيها مش تصوير لجهاز حقيقي.

### هيكل المشروع

```
control_elsayed/
├── control_elsayed.py     البرنامج
├── run.bat                تنصيب المكتبات وتشغيل البرنامج
├── requirements.txt
├── keymap.json            أماكن الأزرار (بيتعدل من وضع التعديل)
├── icon.png / icon.ico    أيقونة البرنامج
├── screenshot-*.png       صور البرنامج
├── setup-diagram.png      رسمة التوصيل
├── LICENSE
└── README.md
```

---

## English

### What it does

**Control Elsayed** mirrors an Android phone into a window on the PC and turns your keyboard and mouse into real touches on the phone.

- Live screen mirroring over USB: `scrcpy-server` streams H.264, PyAV decodes it, pygame draws it.
- A game mode (F1) that grabs the mouse for camera look and maps WASD to an on-screen joystick.
- An edit mode (F2) where you drag the joystick, the look area and every game button to where they belong on the phone screen; the layout is saved to `keymap.json`.
- No root, no app installed on the phone. The server jar is pushed over adb each run and removed when you unplug.

### Requirements

- Windows 10 or 11
- Python 3.10+ with `Add python.exe to PATH` checked at install time
- A USB **data** cable
- Android 5.0+ with Developer options enabled
- `adb.exe` (Android Platform Tools) next to `control_elsayed.py`
- `scrcpy-server` **version 3.3.1** next to `control_elsayed.py`

Neither `adb.exe` nor `scrcpy-server` is included in this repository.

### Setup

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/) and tick **Add python.exe to PATH**.
2. Download [Platform Tools](https://developer.android.com/tools/releases/platform-tools), unzip, and copy `adb.exe`, `AdbWinApi.dll` and `AdbWinUsbApi.dll` next to `control_elsayed.py`.
3. Download `scrcpy-server-v3.3.1` from the [scrcpy 3.3.1 release](https://github.com/Genymobile/scrcpy/releases/tag/v3.3.1), rename it to `scrcpy-server` (no extension), and put it next to `control_elsayed.py`.
4. On the phone: Settings → About phone → tap **Build number** seven times → Developer options → enable **USB debugging**.
5. Connect the cable and accept **Allow USB debugging** on the phone.
6. Run `run.bat`. The first run installs `av`, `pygame-ce` and `numpy`, then starts the app.
7. Press **F2** to place your buttons, then **F1** to play.

### Controls

| Key | Action |
| --- | --- |
| `W` `A` `S` `D` | Joystick, diagonal when combined |
| Mouse move (game mode) | Camera look |
| Mouse wheel (game mode) | Look sensitivity |
| Left click | Touch at the cursor, or the mapped `mouse1` button in game mode |
| `F1` | Toggle game mode (mouse grab) |
| `F2` | Toggle edit mode |
| `F11` | Fullscreen |
| `Esc` | Leave game mode, or send the phone's Back button |
| `F3` / `F4` | Edit mode: set the joystick / look position under the cursor |
| `Delete` | Edit mode: remove the button under the cursor |
| Any letter or digit | Edit mode: save it as a button at the cursor |

### Configuration

`keymap.json` stores everything in 0..1 screen fractions. `joystick` is the joystick centre, `radius` its travel, `look` the camera anchor, `sensitivity` the look speed, and `buttons` maps a key name to a point. The file shipped here is an example; edit mode rewrites it as you go.

### Troubleshooting

- **`adb فشل` / adb failed** — the cable is charge-only, USB debugging is off, or the phone's Allow prompt was never accepted.
- **`scrcpy-server` missing** — the file must be named exactly `scrcpy-server` and sit next to the script; it must be the 3.3.1 build to match `VERSION` at the top of the script.
- **Cannot reach the phone** — a locked screen or a foreground app can stop the server from starting; unlock the phone and retry.
- **Stutter or a black window** — lower `MAX_SIZE`, `FPS` or `BITRATE` at the top of `control_elsayed.py`.
- **No sound** — audio is not part of this build; video only.

### Screenshots

The phone picture inside the two window screenshots is a **simulated stream rendered by the app's own drawing code**, not a photo of a real device — the app needs a phone on the cable to show a real one.

### Project layout

```
control_elsayed.py   the app
run.bat              install dependencies, then run
requirements.txt
keymap.json          button layout, written by edit mode
icon.png / icon.ico  app icon
screenshot-*.png     window screenshots
setup-diagram.png    wiring diagram
LICENSE
```

---

## تطوير / Built by

**أحمد سيد — Ahmed Sayed**
واتساب / WhatsApp: [01012480784](https://wa.me/201012480784)

## License

MIT — see [LICENSE](LICENSE).
