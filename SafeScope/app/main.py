from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk

# Support running as script, as module, and frozen by PyInstaller.
if __package__ in (None, ""):
    _root = Path(__file__).resolve().parent.parent
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))
    from app.analyzer import AnalyzerError, analyze_target
    from app.config import APP_NAME, APP_VERSION, DEFAULT_ENDPOINT, DEFAULT_LANGUAGE, DEFAULT_MODEL, DEFAULT_THEME
    from app.i18n import DEFAULT_EXAMPLE_ENDPOINT, DEFAULT_EXAMPLE_MODEL, LANGUAGES, t
    from app.report import build_report_markdown, save_report
    from app.scanner import ScanError, collect_target_content
    from app.secure_store import SecureStoreError, load_config, save_config
else:
    from .analyzer import AnalyzerError, analyze_target
    from .config import APP_NAME, APP_VERSION, DEFAULT_ENDPOINT, DEFAULT_LANGUAGE, DEFAULT_MODEL, DEFAULT_THEME
    from .i18n import DEFAULT_EXAMPLE_ENDPOINT, DEFAULT_EXAMPLE_MODEL, LANGUAGES, t
    from .report import build_report_markdown, save_report
    from .scanner import ScanError, collect_target_content
    from .secure_store import SecureStoreError, load_config, save_config


THEMES = {
    "light": {
        "bg": "#f5f7fa", "fg": "#1f2933", "muted": "#52606d", "entry_bg": "#ffffff", "entry_fg": "#1f2933",
        "btn_bg": "#1f6feb", "btn_fg": "#ffffff", "btn2_bg": "#e5e7eb", "btn2_fg": "#111827", "output_bg": "#ffffff", "output_fg": "#111827",
    },
    "dark": {
        "bg": "#111827", "fg": "#f3f4f6", "muted": "#cbd5e1", "entry_bg": "#1f2937", "entry_fg": "#f3f4f6",
        "btn_bg": "#2563eb", "btn_fg": "#ffffff", "btn2_bg": "#374151", "btn2_fg": "#f3f4f6", "output_bg": "#0b1220", "output_fg": "#e5e7eb",
    },
}


class SafeScopeApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.geometry("980x820")
        self.root.minsize(860, 680)
        self._set_window_icon()

        self.language_var = tk.StringVar(value=DEFAULT_LANGUAGE)
        self.theme_var = tk.StringVar(value=DEFAULT_THEME)
        self.target_var = tk.StringVar()
        self.endpoint_var = tk.StringVar(value=DEFAULT_ENDPOINT)
        self.api_key_var = tk.StringVar()
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        self.remember_key_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar()

        self._load_saved_config()
        self._build_ui()
        self.apply_theme()
        self.apply_language()

    def _load_saved_config(self) -> None:
        try:
            cfg = load_config()
        except SecureStoreError:
            cfg = {}
        lang = cfg.get("language", DEFAULT_LANGUAGE)
        theme = cfg.get("theme", DEFAULT_THEME)
        self.language_var.set(lang if lang in LANGUAGES else DEFAULT_LANGUAGE)
        self.theme_var.set(theme if theme in THEMES else DEFAULT_THEME)
        self.endpoint_var.set(cfg.get("endpoint", DEFAULT_ENDPOINT))
        self.model_var.set(cfg.get("model", DEFAULT_MODEL))
        self.api_key_var.set(cfg.get("api_key", ""))
        self.remember_key_var.set(bool(cfg.get("api_key")))

    def _set_window_icon(self) -> None:
        candidates = []
        if hasattr(sys, "_MEIPASS"):
            base = Path(getattr(sys, "_MEIPASS"))
            candidates.extend([base / "assets" / "safescope.ico", base / "safescope.ico"])
        here = Path(__file__).resolve().parent.parent
        candidates.extend([here / "assets" / "safescope.ico", here / "safescope.ico"])
        for p in candidates:
            if p.exists():
                try:
                    self.root.iconbitmap(default=str(p))
                except Exception:
                    pass
                return

    def _build_ui(self) -> None:
        self.header = tk.Label(self.root, font=("Segoe UI", 18, "bold"))
        self.header.pack(anchor="w", padx=12, pady=(12, 2))
        self.sub = tk.Label(self.root, font=("Segoe UI", 10))
        self.sub.pack(anchor="w", padx=12, pady=(0, 8))

        topbar = tk.Frame(self.root)
        topbar.pack(fill="x", padx=12, pady=(0, 6))
        self.lang_label = tk.Label(topbar, font=("Segoe UI", 10))
        self.lang_label.pack(side="left")
        self.lang_combo = ttk.Combobox(topbar, state="readonly", values=[f"{k} - {v}" for k, v in LANGUAGES.items()], width=14)
        self.lang_combo.pack(side="left", padx=(6, 14))
        self.lang_combo.bind("<<ComboboxSelected>>", self.on_language_change)
        self._set_lang_combo()

        self.theme_label = tk.Label(topbar, font=("Segoe UI", 10))
        self.theme_label.pack(side="left")
        self.theme_combo = ttk.Combobox(topbar, state="readonly", width=12)
        self.theme_combo.pack(side="left", padx=(6, 14))
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_change)

        self.instructions_btn = tk.Button(topbar, command=self.show_instructions, padx=10, pady=3)
        self.instructions_btn.pack(side="right")

        self.form = tk.Frame(self.root)
        self.form.pack(fill="x", padx=2)
        self.lbl_target = self._add_labeled_entry(self.form, self.target_var, 0)
        self.lbl_endpoint = self._add_labeled_entry(self.form, self.endpoint_var, 1)
        self.lbl_api_key = self._add_labeled_entry(self.form, self.api_key_var, 2, show="*")
        self.lbl_model = self._add_labeled_entry(self.form, self.model_var, 3)

        self.remember_cb = tk.Checkbutton(self.form, variable=self.remember_key_var, anchor="w")
        self.remember_cb.grid(row=4, column=1, sticky="w", padx=10, pady=(0, 6))

        self.ownership_label = tk.Label(self.form, font=("Segoe UI", 10, "bold"))
        self.ownership_label.grid(row=5, column=0, columnspan=2, sticky="w", padx=10, pady=6)
        self.ownership_text = tk.Text(self.form, height=4, wrap="word", font=("Segoe UI", 10))
        self.ownership_text.grid(row=6, column=0, columnspan=2, sticky="we", padx=10, pady=(0, 8))
        self.form.columnconfigure(1, weight=1)

        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(fill="x", padx=12, pady=4)
        self.scan_btn = tk.Button(self.btn_frame, command=self.on_scan, font=("Segoe UI", 10, "bold"), padx=12, pady=6)
        self.scan_btn.pack(side="left")
        self.clear_btn = tk.Button(self.btn_frame, command=self.clear_output, padx=10, pady=6)
        self.clear_btn.pack(side="left", padx=8)
        self.save_btn = tk.Button(self.btn_frame, command=self.save_settings, padx=10, pady=6)
        self.save_btn.pack(side="left")

        self.status_label = tk.Label(self.root, textvariable=self.status_var, anchor="w")
        self.status_label.pack(fill="x", padx=12, pady=(2, 4))
        self.output_label = tk.Label(self.root, font=("Segoe UI", 10, "bold"))
        self.output_label.pack(anchor="w", padx=12)
        self.output = scrolledtext.ScrolledText(self.root, wrap="word", font=("Consolas", 10))
        self.output.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        self.output.configure(state="disabled")

    def _add_labeled_entry(self, parent: tk.Frame, var: tk.StringVar, row: int, show: str | None = None) -> tk.Label:
        lbl = tk.Label(parent, font=("Segoe UI", 10))
        lbl.grid(row=row, column=0, sticky="w", padx=10, pady=6)
        entry = tk.Entry(parent, textvariable=var, font=("Segoe UI", 10), show=show)
        entry.grid(row=row, column=1, sticky="we", padx=10, pady=6)
        setattr(self, f"entry_row_{row}", entry)
        return lbl

    def _set_lang_combo(self) -> None:
        lang = self.language_var.get()
        for i, k in enumerate(LANGUAGES.keys()):
            if k == lang:
                self.lang_combo.current(i)
                return
        self.lang_combo.current(0)

    def on_language_change(self, _=None) -> None:
        val = self.lang_combo.get().split(" - ")[0].strip()
        if val in LANGUAGES:
            self.language_var.set(val)
            self.apply_language()
            self.save_settings(silent=True)

    def on_theme_change(self, _=None) -> None:
        sel = self.theme_combo.get()
        # map displayed label back to key
        for k in THEMES:
            if sel == t(self.language_var.get(), k):
                self.theme_var.set(k)
                break
        self.apply_theme()
        self.save_settings(silent=True)

    def apply_language(self) -> None:
        lang = self.language_var.get()
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.header.config(text=f"{APP_NAME} — {t(lang,'app_subtitle')}")
        self.sub.config(text=t(lang, "app_desc"))
        self.lang_label.config(text=t(lang, "language"))
        self.theme_label.config(text=t(lang, "theme"))
        self.instructions_btn.config(text=t(lang, "instructions_btn"))

        self.lbl_target.config(text=t(lang, "target"))
        self.lbl_endpoint.config(text=t(lang, "endpoint"))
        self.lbl_api_key.config(text=t(lang, "api_key"))
        self.lbl_model.config(text=t(lang, "model"))
        self.remember_cb.config(text=t(lang, "remember_key"))
        self.ownership_label.config(text=t(lang, "ownership_label"))
        self.scan_btn.config(text=t(lang, "run_scan"))
        self.clear_btn.config(text=t(lang, "clear_output"))
        self.save_btn.config(text=t(lang, "save_settings"))
        self.output_label.config(text=t(lang, "output_label"))

        # theme combo labels localized
        cur_theme = self.theme_var.get()
        self.theme_combo["values"] = [t(lang, "light"), t(lang, "dark")]
        self.theme_combo.set(t(lang, cur_theme if cur_theme in THEMES else "light"))

        if not self.status_var.get():
            self.status_var.set(t(lang, "ready"))
        # Fill template only if empty
        if not self.ownership_text.get("1.0", "end").strip():
            self.ownership_text.insert("1.0", t(lang, "ownership_template"))
        # If output is default/empty, set placeholder
        current_out = self.output.get("1.0", "end").strip()
        if not current_out:
            self.append_output(t(lang, "report_placeholder"), clear=True)

    def apply_theme(self) -> None:
        theme = THEMES.get(self.theme_var.get(), THEMES["light"])
        bg, fg, muted = theme["bg"], theme["fg"], theme["muted"]
        self.root.configure(bg=bg)
        for w in [self.header, self.sub, self.lang_label, self.theme_label, self.ownership_label, self.status_label, self.output_label]:
            w.configure(bg=bg, fg=fg)
        self.sub.configure(fg=muted)
        self.status_label.configure(fg=muted)
        for frame in [self.form, self.btn_frame, self.lang_label.master]:
            try:
                frame.configure(bg=bg)
            except Exception:
                pass
        # labels/entries in form
        for child in self.form.winfo_children():
            cls = child.__class__.__name__
            if cls == "Label":
                child.configure(bg=bg, fg=fg)
            elif cls == "Entry":
                child.configure(bg=theme["entry_bg"], fg=theme["entry_fg"], insertbackground=theme["entry_fg"], relief="flat")
            elif cls == "Checkbutton":
                child.configure(bg=bg, fg=fg, activebackground=bg, activeforeground=fg, selectcolor=theme["entry_bg"])
        self.ownership_text.configure(bg=theme["entry_bg"], fg=theme["entry_fg"], insertbackground=theme["entry_fg"], relief="flat")
        self.output.configure(bg=theme["output_bg"], fg=theme["output_fg"], insertbackground=theme["output_fg"], relief="flat")
        self.scan_btn.configure(bg=theme["btn_bg"], fg=theme["btn_fg"], activebackground=theme["btn_bg"], activeforeground=theme["btn_fg"], relief="flat")
        for b in [self.clear_btn, self.save_btn, self.instructions_btn]:
            b.configure(bg=theme["btn2_bg"], fg=theme["btn2_fg"], activebackground=theme["btn2_bg"], activeforeground=theme["btn2_fg"], relief="flat")

    def show_instructions(self) -> None:
        lang = self.language_var.get()
        msg = t(lang, "instructions_body", endpoint=DEFAULT_EXAMPLE_ENDPOINT, model=DEFAULT_EXAMPLE_MODEL)
        win = tk.Toplevel(self.root)
        win.title(t(lang, "instructions_title"))
        win.geometry("760x560")
        theme = THEMES.get(self.theme_var.get(), THEMES["light"])
        win.configure(bg=theme["bg"])
        txt = scrolledtext.ScrolledText(win, wrap="word", font=("Segoe UI", 10))
        txt.pack(fill="both", expand=True, padx=10, pady=10)
        txt.insert("1.0", msg)
        txt.configure(state="disabled", bg=theme["output_bg"], fg=theme["output_fg"])

    def set_status(self, text: str) -> None:
        self.status_var.set(text)
        self.root.update_idletasks()

    def append_output(self, text: str, clear: bool = False) -> None:
        self.output.configure(state="normal")
        if clear:
            self.output.delete("1.0", "end")
        self.output.insert("end", text)
        self.output.see("end")
        self.output.configure(state="disabled")

    def clear_output(self) -> None:
        self.append_output("", clear=True)

    def save_settings(self, silent: bool = False) -> None:
        data = {
            "endpoint": self.endpoint_var.get().strip() or DEFAULT_ENDPOINT,
            "model": self.model_var.get().strip() or DEFAULT_MODEL,
            "language": self.language_var.get() if self.language_var.get() in LANGUAGES else DEFAULT_LANGUAGE,
            "theme": self.theme_var.get() if self.theme_var.get() in THEMES else DEFAULT_THEME,
        }
        if self.remember_key_var.get():
            data["api_key"] = self.api_key_var.get().strip()
        try:
            save_config(data)
        except Exception as e:
            if not silent:
                messagebox.showerror(APP_NAME, t(self.language_var.get(), "err_save", e=e))
            return
        if not silent:
            self.set_status(t(self.language_var.get(), "settings_saved"))

    def validate_ownership(self, text: str) -> str | None:
        lang = self.language_var.get()
        cleaned = " ".join(text.strip().split())
        if not cleaned:
            return t(lang, "ownership_required")
        placeholder_markers = ["[YOUR NAME]", "[DATE]", "[PROJECT/WEBSITE NAME]", "[YOUR SIGNATURE]", "[ВАШЕ ИМЯ]", "[ДАТА]", "[НАЗВАНИЕ ПРОЕКТА/САЙТА]", "[ПОДПИСЬ]", "[您的姓名]", "[日期]", "[项目/网站名称]", "[签名]"]
        if any(p in text for p in placeholder_markers):
            return t(lang, "ownership_placeholders")
        lower = cleaned.lower()
        if not any(w in lower for w in ["own", "permission", "authorized", "authorize", "владе", "разреш", "拥有", "许可", "授权"]):
            return t(lang, "ownership_words")
        if not any(w in lower for w in ["scan", "test", "review", "assess", "authorize", "скан", "тест", "проверк", "разреш", "审", "扫描", "测试", "授权"]):
            return t(lang, "ownership_auth")
        if len(cleaned) < 20:
            return t(lang, "ownership_short")
        return None

    def on_scan(self) -> None:
        lang = self.language_var.get()
        target = self.target_var.get().strip()
        endpoint = self.endpoint_var.get().strip() or DEFAULT_ENDPOINT
        api_key = self.api_key_var.get().strip()
        model = self.model_var.get().strip() or DEFAULT_MODEL
        ownership_note = self.ownership_text.get("1.0", "end").strip()

        if not target:
            messagebox.showerror(APP_NAME, t(lang, "err_target"))
            return
        if not api_key:
            messagebox.showerror(APP_NAME, t(lang, "err_api_key"))
            return
        err = self.validate_ownership(ownership_note)
        if err:
            messagebox.showerror(APP_NAME, err)
            return

        self.save_settings(silent=True)
        self.scan_btn.config(state="disabled")
        self.set_status(t(lang, "collecting"))
        self.append_output(t(lang, "starting_scan", target=target), clear=True)

        thread = threading.Thread(target=self._run_scan, args=(target, endpoint, api_key, model, ownership_note), daemon=True)
        thread.start()

    def _run_scan(self, target: str, endpoint: str, api_key: str, model: str, ownership_note: str) -> None:
        lang = self.language_var.get()
        try:
            target_type, normalized_target, content = collect_target_content(target)
            self._ui_call(lambda: self.set_status(t(lang, "collected")))
            self._ui_call(lambda: self.append_output(f"Target type: {target_type}\nTarget: {normalized_target}\n\n"))

            result = analyze_target(
                endpoint=endpoint, api_key=api_key, model=model, target_type=target_type,
                target=normalized_target, content=content, ownership_note=ownership_note,
            )
            report_md = build_report_markdown(
                target_type=target_type, target=normalized_target, ownership_note=ownership_note, result=result,
            )
            report_path = save_report(report_md, normalized_target)

            def done() -> None:
                self.append_output(report_md + "\n")
                self.append_output(f"\nReport saved to: {report_path}\n")
                self.set_status(t(lang, "scan_complete", name=report_path.name))
                self.scan_btn.config(state="normal")
                messagebox.showinfo(APP_NAME, t(lang, "scan_complete_msg", path=report_path))

            self._ui_call(done)
        except (ScanError, AnalyzerError, SecureStoreError) as e:
            self._ui_error(str(e))
        except Exception as e:
            self._ui_error(f"Unexpected error: {e}")

    def _ui_error(self, msg: str) -> None:
        lang = self.language_var.get()
        def handle() -> None:
            self.set_status(t(lang, "error"))
            self.append_output(f"\nERROR: {msg}\n")
            self.scan_btn.config(state="normal")
            messagebox.showerror(APP_NAME, msg)
        self._ui_call(handle)

    def _ui_call(self, fn) -> None:
        self.root.after(0, fn)


def main() -> None:
    root = tk.Tk()
    app = SafeScopeApp(root)
    root._app = app  # type: ignore[attr-defined]
    root.mainloop()


if __name__ == "__main__":
    main()
