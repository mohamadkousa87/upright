# UpRight — Posture Reminder

A lightweight Windows app that reminds you to fix your sitting posture during
long computer sessions. A small window appears in the center of your screen at
an interval you choose, with a short tip.

برنامج خفيف لويندوز يذكّرك بتعديل جلستك على الكرسي أثناء الجلوس الطويل أمام
الكمبيوتر. تظهر نافذة صغيرة في منتصف الشاشة كل فترة تختارها، مع نصيحة قصيرة.

---

## English

### Features
- Reminder window in the center of the screen.
- Adjustable interval (saved automatically).
- Optional alert sound.
- Bilingual interface: English / Arabic (switch with one button).
- Optional **start automatically with Windows**.
- **Built-in updates**: checks GitHub and lets you update with one click.

### Requirements
- Windows 10 / 11
- **Python 3** for Windows — download from <https://www.python.org/downloads/>
  During installation, tick **"Add Python to PATH"**.
  (Python already includes everything the app needs — no extra packages.)

### Install (for your colleagues)
1. Open the repository: <https://github.com/mohamadkousa87/upright>
2. Click the green **Code** button → **Download ZIP**, then extract it
   anywhere (for example your Desktop).
   *Or*, if you have Git: `git clone https://github.com/mohamadkousa87/upright.git`
3. Double-click **`upright.pyw`** to run it.
4. In the window, set your interval and tick **"Start automatically with
   Windows"** so it runs on every startup.

### Updating
- The app checks for updates automatically on startup. When a newer version
  exists, it asks you — click **Yes** to update, and it restarts itself.
- You can also check any time with the **"Check for updates"** button.

---

## العربية

### المميزات
- نافذة تذكير في منتصف الشاشة.
- فترة قابلة للضبط (تُحفظ تلقائياً).
- صوت تنبيه اختياري.
- واجهة بلغتين: عربي / إنجليزي (التبديل بزر واحد).
- **بدء تلقائي مع ويندوز** (اختياري).
- **تحديث مدمج**: يتحقق من GitHub ويحدّث البرنامج بنقرة واحدة.

### المتطلبات
- ويندوز 10 / 11
- **بايثون 3** لويندوز — حمّله من <https://www.python.org/downloads/>
  أثناء التثبيت ضع علامة على **"Add Python to PATH"**.
  (بايثون يحتوي كل ما يحتاجه البرنامج — لا مكتبات إضافية.)

### التثبيت (لزملائك)
1. افتح المستودع: <https://github.com/mohamadkousa87/upright>
2. اضغط الزر الأخضر **Code** ← **Download ZIP**، ثم فك الضغط في أي مكان
   (مثلاً سطح المكتب).
   *أو* إن كان لديك Git: `git clone https://github.com/mohamadkousa87/upright.git`
3. انقر نقراً مزدوجاً على **`upright.pyw`** لتشغيله.
4. في النافذة، اضبط الفترة وضع علامة على **"البدء تلقائياً مع ويندوز"**
   ليعمل عند كل تشغيل للجهاز.

### التحديث
- يتحقق البرنامج من التحديثات تلقائياً عند بدء التشغيل. وعند توفّر إصدار أحدث
  يسألك — اضغط **نعم** ليحدّث نفسه ويعيد التشغيل.
- يمكنك أيضاً التحقق في أي وقت بزر **"التحقق من التحديثات"**.

---

## For the maintainer — نشر تحديث جديد

When you change `upright.pyw`:
1. Bump `VERSION` inside `upright.pyw` (e.g. `1.1.0` → `1.1.1`).
2. Put the **same** number in `version.txt`.
3. Commit and push to `main`.

Everyone's app will detect the new version and offer to update.

عند تعديل `upright.pyw`:
1. ارفع رقم `VERSION` داخل `upright.pyw` (مثلاً `1.1.0` ← `1.1.1`).
2. ضع **نفس** الرقم في `version.txt`.
3. ثبّت التغييرات وارفعها إلى `main`.

سيكتشف برنامج الجميع الإصدار الجديد ويعرض التحديث.
