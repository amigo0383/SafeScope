from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox


APP_NAME = "SafeScope Uninstaller"


def get_app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def remove_path(p: Path) -> tuple[bool, str]:
    try:
        if not p.exists():
            return True, f"skip: {p}"
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=False)
        else:
            p.unlink()
        return True, f"removed: {p}"
    except Exception as e:
        return False, f"failed: {p} ({e})"


def main() -> int:
    root = get_app_root()
    targets = [
        root / "runtime",
        root / "data",
        root / ".safescope",  # legacy
        root / "reports",     # legacy
        root / "build",
        root / "dist",
        root / "__pycache__",
        root / "app" / "__pycache__",
    ]
    # Also remove generated spec/logs in root
    for pat in ["*.spec", "*.log"]:
        targets.extend(root.glob(pat))

    # Ask confirmation
    r = tk.Tk(); r.withdraw()
    msg = (
        "This will remove SafeScope data and downloaded dependencies from the application folder:\n\n"
        "- runtime/ (downloaded deps, cache, temp, logs)\n"
        "- data/ (config, encrypted key, reports)\n"
        "- legacy .safescope/ and reports/ if present\n\n"
        "The application files themselves may remain. Continue?"
    )
    if not messagebox.askyesno(APP_NAME, msg):
        r.destroy()
        return 0

    results = []
    ok = True
    # Deduplicate
    seen = set()
    uniq = []
    for t in targets:
        k = str(t.resolve()).lower() if t.exists() else str(t).lower()
        if k in seen:
            continue
        seen.add(k)
        uniq.append(t)

    for t in uniq:
        success, line = remove_path(t)
        results.append(line)
        ok = ok and success

    # Try to remove pip cache env files inside runtime only; do not touch user global caches.
    log_path = root / "uninstall.log"
    try:
        log_path.write_text("\n".join(results), encoding="utf-8")
    except Exception:
        pass

    if ok:
        messagebox.showinfo(APP_NAME, "SafeScope data/dependencies were removed.\n\nLog: uninstall.log")
    else:
        messagebox.showwarning(APP_NAME, "Uninstall completed with some errors.\n\nSee uninstall.log for details.")
    r.destroy()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
