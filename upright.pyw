# -*- coding: utf-8 -*-
"""
UpRight - Posture Reminder
يذكّرك بتعديل جلستك على الكرسي أثناء الجلوس الطويل أمام الكمبيوتر.
Reminds you to fix your sitting posture during long computer sessions.

- واجهة بلغتين (عربي / إنجليزي) | Bilingual UI (Arabic / English)
- نافذة تذكير في منتصف الشاشة | Centered reminder window
- فترة قابلة للضبط | Adjustable interval
- صوت تنبيه اختياري | Optional alert sound
- بدء تلقائي مع ويندوز | Optional start with Windows
- تحديث تلقائي من GitHub | Auto-update from GitHub

بدون أي مكتبات خارجية (مكتبات بايثون القياسية فقط).
No external dependencies (Python standard library only).
"""

import os
import sys
import json
import random
import socket
import winreg
import winsound
import threading
import subprocess
import urllib.request
import tkinter as tk
from tkinter import messagebox

# --- تحسين وضوح الخط على شاشات ويندوز عالية الدقة ---
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

# ======================= الثوابت | Constants =======================
VERSION = "1.1.0"
APP_NAME = "UpRight"            # الاسم الإنجليزي الثابت (يظهر دائماً)
LEGACY_APP_NAME = "PostureReminder"  # الاسم القديم للترحيل

# مستودع GitHub للتحديثات | GitHub repo for updates
GITHUB_OWNER = "mohamadkousa87"
GITHUB_REPO = "upright"
GITHUB_BRANCH = "main"
RAW_BASE = "https://raw.githubusercontent.com/{}/{}/{}".format(
    GITHUB_OWNER, GITHUB_REPO, GITHUB_BRANCH)
VERSION_URL = RAW_BASE + "/version.txt"
SCRIPT_URL = RAW_BASE + "/upright.pyw"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT_PATH = os.path.abspath(__file__)
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

DEFAULT_SETTINGS = {
    "interval_minutes": 30,
    "popup_seconds": 30,
    "sound_enabled": True,
    "language": "ar",
}

# ألوان الواجهة | UI colors
BG = "#0f2a43"
CARD = "#16395c"
ACCENT = "#2ecc71"
TEXT = "#ffffff"
MUTED = "#b8cfe0"

_LOCK = None  # قفل النسخة الواحدة | single-instance lock socket


# ======================= الترجمات | Translations =======================
STRINGS = {
    "ar": {
        "subtitle": "يذكّرك بتعديل جلستك أثناء الجلوس الطويل أمام الكمبيوتر",
        "interval": "الفترة بين التذكيرات (بالدقائق):",
        "running": "يعمل — التذكير القادم بعد {} دقيقة",
        "paused": "متوقّف مؤقتاً",
        "pause": "إيقاف مؤقت",
        "resume": "استئناف",
        "test": "تذكير الآن (تجربة)",
        "sound": "  صوت تنبيه مع التذكير",
        "autostart": "  البدء تلقائياً مع ويندوز",
        "check_updates": "التحقق من التحديثات",
        "switch_lang": "English",
        "note": "تصغير النافذة يُبقي البرنامج يعمل في الخلفية.\n"
                "لإيقاف البرنامج كلياً أغلق هذه النافذة.",
        "popup_title": "🪑  حان وقت تعديل جلستك",
        "done": "تم ✓",
        "countdown": "ستُغلق تلقائياً خلال {} ثانية",
        "autostart_on": "تم تفعيل البدء التلقائي مع ويندوز ✓",
        "autostart_off": "تم إلغاء البدء التلقائي",
        "close_q": "إغلاق البرنامج سيوقف التذكيرات.\nهل تريد الإغلاق؟\n\n"
                   "(للإبقاء عليه يعمل في الخلفية صغّر النافذة بدل الإغلاق)",
        "already": "البرنامج يعمل بالفعل.",
        "checking": "جارٍ التحقق من التحديثات...",
        "update_q": "يتوفّر تحديث جديد (الإصدار {}).\nإصدارك الحالي: {}.\n\nهل تريد التحديث الآن؟",
        "updating": "جارٍ تنزيل التحديث...",
        "update_ok": "تم التحديث بنجاح ✓\nسيُعاد تشغيل البرنامج الآن.",
        "update_fail": "تعذّر التحديث.\nتأكد من اتصالك بالإنترنت وحاول لاحقاً.",
        "up_to_date": "أنت تستخدم أحدث إصدار ({}).",
    },
    "en": {
        "subtitle": "Reminds you to fix your posture during long computer sessions",
        "interval": "Reminder interval (minutes):",
        "running": "Running — next reminder in {} min",
        "paused": "Paused",
        "pause": "Pause",
        "resume": "Resume",
        "test": "Remind now (test)",
        "sound": "  Play a sound with the reminder",
        "autostart": "  Start automatically with Windows",
        "check_updates": "Check for updates",
        "switch_lang": "العربية",
        "note": "Minimizing keeps it running in the background.\n"
                "To stop it completely, close this window.",
        "popup_title": "🪑  Time to fix your posture",
        "done": "Done ✓",
        "countdown": "Closing automatically in {} s",
        "autostart_on": "Start with Windows enabled ✓",
        "autostart_off": "Start with Windows disabled",
        "close_q": "Closing will stop the reminders.\nDo you want to close?\n\n"
                   "(To keep it running in the background, minimize instead of closing)",
        "already": "UpRight is already running.",
        "checking": "Checking for updates...",
        "update_q": "A new version ({}) is available.\nYour version: {}.\n\nUpdate now?",
        "updating": "Downloading update...",
        "update_ok": "Updated successfully ✓\nThe app will restart now.",
        "update_fail": "Update failed.\nCheck your internet connection and try again.",
        "up_to_date": "You are on the latest version ({}).",
    },
}

TIPS = {
    "ar": [
        "اجلس بظهر مستقيم ومسنود بالكامل على ظهر الكرسي.",
        "أنزِل كتفيك واسترخِ بهما بعيداً عن أذنيك.",
        "اجعل أعلى الشاشة بمستوى عينيك على بُعد ذراع تقريباً.",
        "ضع قدميك مسطّحتين على الأرض والركبتان بزاوية ٩٠ درجة.",
        "قف وتمشَّ دقيقة واحدة، ومدّد ظهرك برفق.",
        "أرِح عينيك: انظر إلى نقطة بعيدة لمدة ٢٠ ثانية.",
        "حرّك رقبتك بلطف يميناً ويساراً وللأعلى وللأسفل.",
        "اسحب كتفيك إلى الخلف وافرد صدرك لبضع ثوانٍ.",
        "اجعل مرفقيك قريبين من جسمك بزاوية ٩٠ درجة.",
        "خذ نفساً عميقاً واشرب رشفة ماء.",
        "باعِد بين لوحة المفاتيح وحافة الطاولة لتسند معصميك.",
        "لا تحنِ رقبتك للأمام؛ قرّب الشاشة بدل إمالة الرأس.",
    ],
    "en": [
        "Sit up straight with your back fully supported by the chair.",
        "Drop and relax your shoulders away from your ears.",
        "Keep the top of the screen at eye level, about an arm away.",
        "Place your feet flat on the floor, knees at about 90 degrees.",
        "Stand up and walk for a minute, and gently stretch your back.",
        "Rest your eyes: look at something far away for 20 seconds.",
        "Gently move your neck left, right, up and down.",
        "Pull your shoulders back and open your chest for a few seconds.",
        "Keep your elbows close to your body at about 90 degrees.",
        "Take a deep breath and drink a sip of water.",
        "Leave space between the keyboard and desk edge to rest your wrists.",
        "Don't bend your neck forward; move the screen closer instead.",
    ],
}


# ======================= الإعدادات | Settings =======================
def load_settings():
    s = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            s.update({k: data[k] for k in DEFAULT_SETTINGS if k in data})
    except Exception:
        pass
    try:
        s["interval_minutes"] = max(1, min(600, int(s["interval_minutes"])))
    except Exception:
        s["interval_minutes"] = DEFAULT_SETTINGS["interval_minutes"]
    try:
        s["popup_seconds"] = max(5, min(300, int(s["popup_seconds"])))
    except Exception:
        s["popup_seconds"] = DEFAULT_SETTINGS["popup_seconds"]
    s["sound_enabled"] = bool(s.get("sound_enabled", True))
    if s.get("language") not in ("ar", "en"):
        s["language"] = "ar"
    return s


def save_settings(s):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def play_alert():
    try:
        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception:
        try:
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except Exception:
            pass


# ======================= البدء التلقائي | Autostart =======================
def pythonw_path():
    exe = sys.executable
    d, _ = os.path.split(exe)
    cand = os.path.join(d, "pythonw.exe")
    return cand if os.path.exists(cand) else exe


def _open_run_key():
    try:
        return winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                              winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE)
    except FileNotFoundError:
        return winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY)


def set_autostart(enabled):
    key = _open_run_key()
    try:
        if enabled:
            cmd = '"{}" "{}" --minimized'.format(pythonw_path(), SCRIPT_PATH)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
        return True
    except Exception as e:
        messagebox.showerror(APP_NAME, str(e))
        return False
    finally:
        winreg.CloseKey(key)


def is_autostart():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_QUERY_VALUE)
    except FileNotFoundError:
        return False
    try:
        winreg.QueryValueEx(key, APP_NAME)
        return True
    except FileNotFoundError:
        return False
    finally:
        winreg.CloseKey(key)


def migrate_legacy_autostart():
    """ينقل البدء التلقائي من الاسم القديم إلى الجديد إن وُجد."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                             winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE)
    except FileNotFoundError:
        return
    try:
        had_legacy = False
        try:
            winreg.QueryValueEx(key, LEGACY_APP_NAME)
            had_legacy = True
        except FileNotFoundError:
            pass
        if had_legacy:
            try:
                winreg.DeleteValue(key, LEGACY_APP_NAME)
            except FileNotFoundError:
                pass
            cmd = '"{}" "{}" --minimized'.format(pythonw_path(), SCRIPT_PATH)
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
    except Exception:
        pass
    finally:
        winreg.CloseKey(key)


# ======================= التحديث | Updates =======================
def parse_version(s):
    try:
        return tuple(int(p) for p in str(s).strip().split("."))
    except Exception:
        return (0,)


def fetch_url(url, binary=False, timeout=10):
    req = urllib.request.Request(url, headers={
        "User-Agent": "UpRight-Updater",
        "Cache-Control": "no-cache",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


# ======================= نافذة التذكير | Reminder popup =======================
class ReminderPopup(tk.Toplevel):
    def __init__(self, master, tip, seconds, lang):
        super().__init__(master)
        t = STRINGS[lang]
        anchor = "e" if lang == "ar" else "w"
        justify = "right" if lang == "ar" else "left"
        self.title(APP_NAME)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.seconds_left = int(seconds)
        self._job = None

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(padx=24, pady=22)

        tk.Label(wrap, text=t["popup_title"], font=("Segoe UI", 22, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(0, 14))

        card = tk.Frame(wrap, bg=CARD)
        card.pack(fill="x", pady=(0, 16))
        tk.Label(card, text=tip, font=("Segoe UI", 16), bg=CARD, fg=TEXT,
                 wraplength=420, justify=justify, anchor=anchor).pack(
                     padx=18, pady=18, fill="x")

        btn = tk.Button(wrap, text=t["done"], font=("Segoe UI", 14, "bold"),
                        bg=ACCENT, fg="#0b2b18", activebackground="#27ae60",
                        relief="flat", padx=30, pady=8, cursor="hand2",
                        command=self.close)
        btn.pack()

        self._t = t
        self.count_lbl = tk.Label(wrap, text="", font=("Segoe UI", 10),
                                  bg=BG, fg=MUTED)
        self.count_lbl.pack(pady=(12, 0))

        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        self.bind("<Return>", lambda e: self.close())

        self.update_idletasks()
        self._center()
        self.lift()
        self.focus_force()
        btn.focus_set()
        self._tick()

    def _center(self):
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry("+{}+{}".format((sw - w) // 2, (sh - h) // 3))

    def _tick(self):
        if self.seconds_left <= 0:
            self.close()
            return
        self.count_lbl.config(text=self._t["countdown"].format(self.seconds_left))
        self.seconds_left -= 1
        self._job = self.after(1000, self._tick)

    def close(self):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        try:
            self.destroy()
        except Exception:
            pass


# ======================= التطبيق الرئيسي | Main app =======================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        self.lang = self.settings["language"]
        self.title(APP_NAME)
        self.configure(bg=BG)
        self.resizable(False, False)
        self._timer_job = None
        self._paused = False

        self.interval_var = tk.IntVar(value=self.settings["interval_minutes"])
        self.autostart_var = tk.BooleanVar(value=is_autostart())
        self.sound_var = tk.BooleanVar(value=self.settings["sound_enabled"])

        self._build_ui()
        self._center_small()
        self.start_timer()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        if "--minimized" in sys.argv:
            self.after(200, self.iconify)

        # تحقق صامت من التحديثات عند بدء التشغيل
        self.after(3000, lambda: self.check_updates(manual=False))

    # ---------- بناء الواجهة ----------
    def _t(self, key):
        return STRINGS[self.lang][key]

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()
        anchor = "e" if self.lang == "ar" else "w"
        justify = "right" if self.lang == "ar" else "left"

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=16, pady=(14, 2))
        tk.Button(header, text=self._t("switch_lang"), font=("Segoe UI", 9),
                  relief="flat", bg=CARD, fg=TEXT, activebackground="#1f4a74",
                  cursor="hand2", padx=10, command=self.toggle_language
                  ).pack(side=("left" if self.lang == "ar" else "right"))

        tk.Label(self, text=APP_NAME, font=("Segoe UI", 20, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(2, 2))
        tk.Label(self, text=self._t("subtitle"), font=("Segoe UI", 10),
                 bg=BG, fg=MUTED, wraplength=360, justify=justify).pack(
                     pady=(0, 12), padx=20)

        box = tk.Frame(self, bg=CARD)
        box.pack(fill="x", padx=20, pady=(0, 14))
        row = tk.Frame(box, bg=CARD)
        row.pack(fill="x", padx=16, pady=14)
        lbl_side = "right" if self.lang == "ar" else "left"
        spin_side = "left" if self.lang == "ar" else "right"
        tk.Label(row, text=self._t("interval"), font=("Segoe UI", 11),
                 bg=CARD, fg=TEXT).pack(side=lbl_side)
        self.spin = tk.Spinbox(row, from_=1, to=600, width=6, justify="center",
                               font=("Segoe UI", 12), textvariable=self.interval_var,
                               command=self.on_interval_change)
        self.spin.pack(side=spin_side)
        self.spin.bind("<FocusOut>", lambda e: self.on_interval_change())
        self.spin.bind("<Return>", lambda e: self.on_interval_change())

        self.status_lbl = tk.Label(self, text="", font=("Segoe UI", 11, "bold"),
                                   bg=BG, fg=ACCENT, wraplength=360, justify=justify)
        self.status_lbl.pack(pady=(0, 10), padx=20)

        btns = tk.Frame(self, bg=BG)
        btns.pack(pady=(0, 6))
        self.toggle_btn = tk.Button(btns, text=self._t("pause"),
                                    font=("Segoe UI", 11, "bold"), width=11,
                                    relief="flat", bg="#e67e22", fg="white",
                                    activebackground="#d35400", cursor="hand2",
                                    command=self.toggle_timer)
        self.toggle_btn.pack(side="right", padx=6)
        tk.Button(btns, text=self._t("test"), font=("Segoe UI", 11), width=16,
                  relief="flat", bg="#3498db", fg="white",
                  activebackground="#2980b9", cursor="hand2",
                  command=self.show_reminder).pack(side="right", padx=6)

        tk.Checkbutton(self, text=self._t("sound"), font=("Segoe UI", 11),
                       variable=self.sound_var, bg=BG, fg=TEXT, selectcolor=CARD,
                       activebackground=BG, activeforeground=TEXT, anchor=anchor,
                       command=self.on_sound_toggle).pack(pady=(10, 0), padx=20, fill="x")
        tk.Checkbutton(self, text=self._t("autostart"), font=("Segoe UI", 11),
                       variable=self.autostart_var, bg=BG, fg=TEXT, selectcolor=CARD,
                       activebackground=BG, activeforeground=TEXT, anchor=anchor,
                       command=self.on_autostart_toggle).pack(pady=(6, 4), padx=20, fill="x")

        tk.Button(self, text=self._t("check_updates"), font=("Segoe UI", 10),
                  relief="flat", bg=CARD, fg=TEXT, activebackground="#1f4a74",
                  cursor="hand2", padx=12, pady=4,
                  command=lambda: self.check_updates(manual=True)).pack(pady=(8, 2))

        tk.Label(self, text=self._t("note"), font=("Segoe UI", 9),
                 bg=BG, fg=MUTED, justify=justify).pack(pady=(4, 6), padx=20)
        tk.Label(self, text="{}  v{}".format(APP_NAME, VERSION),
                 font=("Segoe UI", 8), bg=BG, fg=MUTED).pack(pady=(0, 12))

        self._refresh_status()

    def _center_small(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry("+{}+{}".format((sw - w) // 2, (sh - h) // 4))

    def toggle_language(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        self.settings["language"] = self.lang
        save_settings(self.settings)
        self._build_ui()
        self._center_small()

    # ---------- المؤقّت ----------
    @property
    def running(self):
        return self._timer_job is not None

    def start_timer(self):
        self.cancel_timer()
        self._paused = False
        minutes = self.interval_var.get()
        self._timer_job = self.after(minutes * 60 * 1000, self._fire)
        self._refresh_status()

    def cancel_timer(self):
        if self._timer_job is not None:
            try:
                self.after_cancel(self._timer_job)
            except Exception:
                pass
            self._timer_job = None

    def _fire(self):
        self._timer_job = None
        self.show_reminder()
        self.start_timer()

    def toggle_timer(self):
        if self.running:
            self.cancel_timer()
            self._paused = True
            self.toggle_btn.config(text=self._t("resume"), bg=ACCENT,
                                   activebackground="#27ae60", fg="#0b2b18")
            self.status_lbl.config(text=self._t("paused"), fg=MUTED)
        else:
            self.start_timer()
            self.toggle_btn.config(text=self._t("pause"), bg="#e67e22",
                                   activebackground="#d35400", fg="white")

    def show_reminder(self):
        if self.settings.get("sound_enabled", True):
            play_alert()
        tip = random.choice(TIPS[self.lang])
        ReminderPopup(self, tip, self.settings["popup_seconds"], self.lang)

    def _refresh_status(self):
        if self._paused:
            self.toggle_btn.config(text=self._t("resume"), bg=ACCENT,
                                   activebackground="#27ae60", fg="#0b2b18")
            self.status_lbl.config(text=self._t("paused"), fg=MUTED)
        else:
            self.toggle_btn.config(text=self._t("pause"), bg="#e67e22",
                                   activebackground="#d35400", fg="white")
            self.status_lbl.config(
                text=self._t("running").format(self.interval_var.get()), fg=ACCENT)

    # ---------- أحداث الإعدادات ----------
    def on_interval_change(self):
        try:
            v = int(self.interval_var.get())
        except Exception:
            v = DEFAULT_SETTINGS["interval_minutes"]
        v = max(1, min(600, v))
        self.interval_var.set(v)
        self.settings["interval_minutes"] = v
        save_settings(self.settings)
        if self.running:
            self.start_timer()

    def on_sound_toggle(self):
        self.settings["sound_enabled"] = bool(self.sound_var.get())
        save_settings(self.settings)
        if self.settings["sound_enabled"]:
            play_alert()

    def on_autostart_toggle(self):
        want = self.autostart_var.get()
        if not set_autostart(want):
            self.autostart_var.set(is_autostart())
            return
        self.status_lbl.config(
            text=self._t("autostart_on") if want else self._t("autostart_off"),
            fg=ACCENT if want else MUTED)
        self.after(2500, self._refresh_status)

    # ---------- التحديث ----------
    def check_updates(self, manual=False):
        if manual:
            self.status_lbl.config(text=self._t("checking"), fg=MUTED)
        threading.Thread(target=self._check_worker, args=(manual,), daemon=True).start()

    def _check_worker(self, manual):
        try:
            remote = fetch_url(VERSION_URL).strip()
            err = None
        except Exception:
            remote, err = None, True
        self.after(0, lambda: self._on_check_result(remote, err, manual))

    def _on_check_result(self, remote, err, manual):
        if err or not remote:
            if manual:
                messagebox.showwarning(APP_NAME, self._t("update_fail"))
            self._refresh_status()
            return
        if parse_version(remote) > parse_version(VERSION):
            if messagebox.askyesno(APP_NAME, self._t("update_q").format(remote, VERSION)):
                self._do_update()
            else:
                self._refresh_status()
        else:
            if manual:
                messagebox.showinfo(APP_NAME, self._t("up_to_date").format(VERSION))
            self._refresh_status()

    def _do_update(self):
        self.status_lbl.config(text=self._t("updating"), fg=MUTED)
        threading.Thread(target=self._update_worker, daemon=True).start()

    def _update_worker(self):
        try:
            data = fetch_url(SCRIPT_URL, binary=True)
            # تحقق بسيط أن الملف صالح وليس صفحة خطأ
            if b"class App" not in data or len(data) < 1000:
                raise ValueError("invalid download")
            with open(SCRIPT_PATH, "wb") as f:
                f.write(data)
            ok = True
        except Exception:
            ok = False
        self.after(0, lambda: self._on_update_done(ok))

    def _on_update_done(self, ok):
        if not ok:
            messagebox.showwarning(APP_NAME, self._t("update_fail"))
            self._refresh_status()
            return
        messagebox.showinfo(APP_NAME, self._t("update_ok"))
        self.relaunch()

    def relaunch(self):
        global _LOCK
        self.cancel_timer()
        try:
            if _LOCK is not None:
                _LOCK.close()  # حرّر القفل كي تبدأ النسخة الجديدة
        except Exception:
            pass
        try:
            subprocess.Popen([pythonw_path(), SCRIPT_PATH])
        except Exception:
            pass
        self.destroy()

    def on_close(self):
        if messagebox.askyesno(APP_NAME, self._t("close_q")):
            self.cancel_timer()
            self.destroy()


def main():
    global _LOCK
    migrate_legacy_autostart()
    _LOCK = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        _LOCK.bind(("127.0.0.1", 50573))
    except OSError:
        root = tk.Tk()
        root.withdraw()
        if "--minimized" not in sys.argv:
            s = load_settings()
            messagebox.showinfo(APP_NAME, STRINGS[s["language"]]["already"])
        root.destroy()
        return
    App().mainloop()


if __name__ == "__main__":
    main()
