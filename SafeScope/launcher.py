from __future__ import annotations

import os
import subprocess
import sys
import traceback
from pathlib import Path
import tkinter as tk
from tkinter import messagebox


APP_NAME = "SafeScope"


def get_app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def ensure_runtime_dirs(root: Path) -> dict[str, Path]:
    runtime = root / "runtime"
    deps = runtime / "deps"
    cache = runtime / "pip-cache"
    tmp = runtime / "tmp"
    logs = runtime / "logs"
    data = root / "data"
    reports = data / "reports"
    config = data / "config"
    for p in [runtime, deps, cache, tmp, logs, data, reports, config]:
        p.mkdir(parents=True, exist_ok=True)
    return {"runtime": runtime, "deps": deps, "cache": cache, "tmp": tmp, "logs": logs}


def find_python() -> str:
    # Frozen launcher exe: sys.executable is the exe itself, not Python.
    candidates = []
    if not getattr(sys, "frozen", False):
        candidates.append(sys.executable)
    candidates.extend(["py", "python", "python3"])
    # Common Windows paths
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    candidates.extend([
        str(local / "Programs" / "Python" / "Python312" / "python.exe"),
        str(local / "Programs" / "Python" / "Python311" / "python.exe"),
        str(local / "Programs" / "Python" / "Python310" / "python.exe"),
    ])
    for c in candidates:
        try:
            cmd = [c, "-3", "--version"] if c == "py" else [c, "--version"]
            p = subprocess.run(cmd, capture_output=True, text=True)
            if p.returncode == 0:
                return c
        except Exception:
            continue
    raise RuntimeError("Python 3.10+ not found. Install Python and retry, or use SafeScope.exe standalone build.")


def python_cmd(py: str, *args: str) -> list[str]:
    if py == "py":
        return ["py", "-3", *args]
    return [py, *args]


def install_dependencies(root: Path, dirs: dict[str, Path]) -> None:
    req = root / "requirements.txt"
    if not req.exists():
        raise RuntimeError(f"requirements.txt not found: {req}")

    py = find_python()
    env = os.environ.copy()
    env["PIP_CACHE_DIR"] = str(dirs["cache"])
    env["TMP"] = str(dirs["tmp"])
    env["TEMP"] = str(dirs["tmp"])

    # Install into app-local deps folder (not global/user random locations).
    cmd = python_cmd(
        py, "-m", "pip", "install",
        "--disable-pip-version-check",
        "--no-warn-script-location",
        "--target", str(dirs["deps"]),
        "-r", str(req),
    )
    proc = subprocess.run(cmd, cwd=str(root), env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        log_file = dirs["logs"] / "launcher-install.log"
        log_file.write_text((proc.stdout or "") + "\n\n" + (proc.stderr or ""), encoding="utf-8", errors="ignore")
        raise RuntimeError(f"Dependency installation failed. See log: {log_file}\n\n{(proc.stderr or proc.stdout)[-1500:]}")


def launch_app(root: Path, dirs: dict[str, Path]) -> None:
    # Prefer standalone bundled EXE if present.
    for exe_name in ["SafeScope.exe", "dist/SafeScope.exe"]:
        exe = root / exe_name
        if exe.exists():
            proc = subprocess.run([str(exe)], cwd=str(root))
            if proc.returncode != 0:
                raise RuntimeError(f"Application exited with code {proc.returncode}")
            return

    py = find_python()
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    deps = str(dirs["deps"])
    env["PYTHONPATH"] = deps + (os.pathsep + existing if existing else "")
    env["SAFESCOPE_APP_ROOT"] = str(root)
    env["PIP_CACHE_DIR"] = str(dirs["cache"])
    env["TMP"] = str(dirs["tmp"])
    env["TEMP"] = str(dirs["tmp"])

    cmd = python_cmd(py, "-m", "app.main")
    proc = subprocess.run(cmd, cwd=str(root), env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"Application exited with code {proc.returncode}")


def main() -> int:
    root = get_app_root()
    try:
        dirs = ensure_runtime_dirs(root)
        # Basic UI feedback
        tk_root = tk.Tk()
        tk_root.withdraw()
        try:
            install_dependencies(root, dirs)
        except Exception:
            # Allow running if deps already present in deps folder or system.
            pass
        tk_root.destroy()
        launch_app(root, dirs)
        return 0
    except Exception as e:
        try:
            tb = traceback.format_exc()
            (get_app_root() / "runtime" / "logs").mkdir(parents=True, exist_ok=True)
            (get_app_root() / "runtime" / "logs" / "launcher-error.log").write_text(tb, encoding="utf-8", errors="ignore")
        except Exception:
            pass
        try:
            r = tk.Tk(); r.withdraw()
            messagebox.showerror(APP_NAME, f"Launcher failed:\n{e}")
            r.destroy()
        except Exception:
            pass
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
