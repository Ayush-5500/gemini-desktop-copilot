import os, sys, json, tkinter as tk
import customtkinter as ctk
from PIL import Image
from pynput import keyboard as kb
from gemini_agent import Agent

# next to the .exe when packaged (a one-file .exe unpacks to a temp folder that is wiped on exit)
APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
CONFIG = os.path.join(APP_DIR, "config.json")

def load_cfg():
    try:
        return json.load(open(CONFIG, encoding="utf-8"))
    except Exception:
        return {}

def save_cfg(data):
    json.dump(data, open(CONFIG, "w", encoding="utf-8"), indent=2)

# ─────────────────────────── THEME ───────────────────────────
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        cfg = load_cfg()

        self.title("Gemini Desktop Copilot")
        self.geometry("860x620")
        self.resizable(True, True)
        self.attributes("-topmost", cfg.get("always_on_top", True))

        api_key  = cfg.get("api_key", "")
        model    = cfg.get("model", "gemini-flash-lite-latest")
        self.agent = Agent(api_key=api_key, model=model)

        self._build(cfg)
        self._start_hotkey()

    # ───────── UI ─────────
    def _build(self, cfg):
        FONT_H = ctk.CTkFont(size=13, weight="bold")
        FONT   = ctk.CTkFont(size=12)
        MONO   = ctk.CTkFont(family="Consolas", size=11)

        # ── Top bar ──
        bar = ctk.CTkFrame(self, corner_radius=10, fg_color="#1a1a2e")
        bar.pack(fill="x", padx=12, pady=(10, 4))

        ctk.CTkLabel(bar, text="🤖 Gemini Desktop Copilot", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left", padx=12, pady=8)

        self._top_var = tk.BooleanVar(value=cfg.get("always_on_top", True))
        ctk.CTkCheckBox(bar, text="On Top", variable=self._top_var, command=self._toggle_top, font=FONT).pack(side="right", padx=12)

        # ── Settings card ──
        sc = ctk.CTkFrame(self, corner_radius=10)
        sc.pack(fill="x", padx=12, pady=4)

        # Row 1 — API key
        ctk.CTkLabel(sc, text="API Key:", font=FONT_H).grid(row=0, column=0, padx=10, pady=8, sticky="w")
        self._key = ctk.CTkEntry(sc, width=360, placeholder_text="Paste your Google AI Studio key…", show="•")
        self._key.insert(0, cfg.get("api_key", ""))
        self._key.grid(row=0, column=1, padx=6, pady=8, sticky="w")
        ctk.CTkButton(sc, text="Save", width=70, command=self._save).grid(row=0, column=2, padx=4)
        ctk.CTkButton(sc, text="Test", width=80, fg_color="#2563EB", command=self._test).grid(row=0, column=3, padx=4)

        # Row 2 — model + mode
        ctk.CTkLabel(sc, text="Model:", font=FONT_H).grid(row=1, column=0, padx=10, pady=(0,8), sticky="w")
        self._model = ctk.StringVar(value=cfg.get("model", "gemini-flash-lite-latest"))
        ctk.CTkOptionMenu(sc, variable=self._model, width=220,
            values=["gemini-flash-lite-latest","gemini-3.1-flash-lite","gemini-3-flash-preview"],
            command=lambda _: self._save()
        ).grid(row=1, column=1, padx=6, pady=(0,8), sticky="w")

        ctk.CTkLabel(sc, text="Mode:", font=FONT_H).grid(row=1, column=2, padx=4, pady=(0,8), sticky="e")
        self._mode = ctk.StringVar(value=cfg.get("mode", "vision"))
        ctk.CTkOptionMenu(sc, variable=self._mode, width=130,
            values=["vision","no_vision"],
            command=lambda _: self._save()
        ).grid(row=1, column=3, padx=4, pady=(0,8), sticky="w")

        # ── Task box ──
        tf = ctk.CTkFrame(self, corner_radius=10)
        tf.pack(fill="x", padx=12, pady=4)

        ctk.CTkLabel(tf, text="Task:", font=FONT_H).pack(anchor="w", padx=12, pady=(8,2))
        self._task = ctk.CTkTextbox(tf, height=56, font=FONT)
        self._task.pack(fill="x", padx=12, pady=(0,4))
        self._task.insert("1.0", "Open Notepad and type a Python calculator script")

        bf = ctk.CTkFrame(tf, fg_color="transparent")
        bf.pack(fill="x", padx=12, pady=(0,8))
        self._btn_run = ctk.CTkButton(bf, text="▶  Start", height=36, fg_color="#16a34a", hover_color="#15803d",
                                       font=ctk.CTkFont(size=13, weight="bold"), command=self._start)
        self._btn_run.pack(side="left", expand=True, fill="x", padx=(0,6))
        ctk.CTkButton(bf, text="⏹  Stop (F12)", height=36, fg_color="#dc2626", hover_color="#b91c1c",
                      font=ctk.CTkFont(size=13, weight="bold"), command=self._stop
        ).pack(side="right", expand=True, fill="x")

        # ── Log + Thumbnail ──
        body = ctk.CTkFrame(self, corner_radius=10)
        body.pack(fill="both", expand=True, padx=12, pady=(4,12))

        log_f = ctk.CTkFrame(body, fg_color="transparent")
        log_f.pack(side="left", fill="both", expand=True, padx=(10,4), pady=8)
        ctk.CTkLabel(log_f, text="Activity Feed", font=FONT_H).pack(anchor="w")
        self._log = ctk.CTkTextbox(log_f, font=MONO, state="disabled")
        self._log.pack(fill="both", expand=True)

        # ── Side panel (thumbnail + hints) ──
        side = ctk.CTkFrame(body, width=220, corner_radius=8)
        side.pack(side="right", fill="y", padx=(4,8), pady=8)
        ctk.CTkLabel(side, text="AI Vision Eye", font=FONT_H).pack(padx=8, pady=(6,2))
        self._thumb = ctk.CTkLabel(side, text="Waiting…", width=200, height=130, fg_color="#0f172a", corner_radius=6)
        self._thumb.pack(padx=8, pady=(0,6))
        hint = ctk.CTkTextbox(side, font=ctk.CTkFont(size=10), fg_color="#0f172a", height=140)
        hint.pack(fill="both", expand=True, padx=8, pady=(0,8))
        hint.insert("1.0", "💡 Tips:\n• F12 → Emergency stop\n• Flick mouse to any corner to abort\n• Vision mode sees your screen\n• No-vision mode runs commands only")
        hint.configure(state="disabled")

    # ───────── Helpers ─────────
    def _log_msg(self, msg: str):
        self.after(0, lambda: self._append(msg))

    def _append(self, msg: str):
        self._log.configure(state="normal")
        self._log.insert("end", msg + "\n")
        self._log.see("end")
        self._log.configure(state="disabled")

    def _toggle_top(self):
        self.attributes("-topmost", self._top_var.get())
        self._save()

    def _save(self):
        cfg = {
            "api_key": self._key.get().strip(),
            "model": self._model.get(),
            "mode": self._mode.get(),
            "always_on_top": self._top_var.get(),
        }
        save_cfg(cfg)
        self.agent.update(cfg["api_key"], cfg["model"])

    def _test(self):
        self._log_msg("🔍 Testing connection…")
        import threading
        def go():
            self.agent.update(self._key.get().strip(), self._model.get())
            ok, msg = self.agent.client.test()
            self._log_msg(msg)
            if ok: self._save()
        threading.Thread(target=go, daemon=True).start()

    def _start(self):
        key  = self._key.get().strip()
        task = self._task.get("1.0", "end").strip()
        if not key:  return self._log_msg("⚠ Enter API key first.")
        if not task: return self._log_msg("⚠ Enter a task first.")
        self._save()
        self._btn_run.configure(state="disabled", fg_color="#6b7280")
        self._log_msg(f"\n── New Task ──────────────\n📌 {task}\n")

        def thumb_cb(img):
            t = img.copy(); t.thumbnail((200, 130))
            ci = ctk.CTkImage(light_image=t, dark_image=t, size=t.size)
            self.after(0, lambda: self._thumb.configure(image=ci, text=""))

        def done_cb(success, msg):
            self.after(0, lambda: self._btn_run.configure(state="normal", fg_color="#16a34a"))
            self._log_msg(f"{'✅' if success else '⚠'} {msg}\n")

        self.agent.run(
            goal=task,
            mode=self._mode.get(),
            max_steps=25,
            on_log=self._log_msg,
            on_thumb=thumb_cb,
            on_done=done_cb,
        )

    def _stop(self):
        self.agent.stop()
        self._log_msg("🛑 Stopped.")
        self._btn_run.configure(state="normal", fg_color="#16a34a")

    def _start_hotkey(self):
        def on_press(key):
            if key == kb.Key.f12:
                self._stop()
        lst = kb.Listener(on_press=on_press)
        lst.daemon = True
        lst.start()

if __name__ == "__main__":
    App().mainloop()
