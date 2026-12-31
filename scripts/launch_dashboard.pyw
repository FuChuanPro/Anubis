"""Silent Windows Start Menu Native-App Launcher for 「全视之眼 · THE ALL-SEEING EYE」 (Anubis v3.0).

Launching this entry automatically:
1. Starts BOTH local Harnesses (Antigravity + Codex Desktop) if not already running
2. Starts the silent background monitor & game-aware notification daemon on 127.0.0.1:8765
3. Opens 「全视之眼」 in a standalone frameless App window (Edge/Chrome --app mode)
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.harness_launcher import ensure_harnesses_running

HOST = "127.0.0.1"
PORT = 8765
URL = f"http://{HOST}:{PORT}"
HEALTH_URL = f"{URL}/api/health"
_LOCAL_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def is_server_up() -> bool:
    try:
        with _LOCAL_OPENER.open(HEALTH_URL, timeout=0.8) as resp:
            return resp.status == 200
    except Exception:
        return False


def _find_app_shell_browser() -> Path | None:
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def _stamp_native_taskbar_icon(timeout_seconds: float = 6.0) -> bool:
    """Stamp our crisp multi-DPI native .ico directly onto the Edge --app HWND (WM_SETICON)."""
    if os.name != "nt":
        return False
    import ctypes
    import ctypes.wintypes as wt

    ico_path = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "AllSeeingEye" / "all_seeing_eye_v1.ico"
    if not ico_path.exists():
        ico_path = ROOT_DIR / "assets" / "all_seeing_eye_logo.ico"
    if not ico_path.exists():
        return False

    u32 = ctypes.WinDLL("user32", use_last_error=True)
    u32.LoadImageW.argtypes = [wt.HINSTANCE, wt.LPCWSTR, wt.UINT, ctypes.c_int, ctypes.c_int, wt.UINT]
    u32.LoadImageW.restype = wt.HANDLE
    u32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
    u32.SendMessageW.restype = wt.LPARAM

    IMAGE_ICON = 1
    LR_LOADFROMFILE = 0x00000010
    WM_SETICON = 0x0080
    ICON_SMALL = 0
    ICON_BIG = 1

    # Query exact system icon metrics at current DPI (e.g. 48px big / 24px small at 150% DPI)
    big_w = max(32, u32.GetSystemMetrics(11))    # SM_CXICON
    big_h = max(32, u32.GetSystemMetrics(12))    # SM_CYICON
    sm_w = max(16, u32.GetSystemMetrics(49))     # SM_CXSMICON
    sm_h = max(16, u32.GetSystemMetrics(50))     # SM_CYSMICON

    h_big = u32.LoadImageW(None, str(ico_path), IMAGE_ICON, big_w, big_h, LR_LOADFROMFILE)
    h_small = u32.LoadImageW(None, str(ico_path), IMAGE_ICON, sm_w, sm_h, LR_LOADFROMFILE)
    if not h_big and not h_small:
        return False

    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    deadline = time.time() + timeout_seconds
    stamped = False
    while time.time() < deadline:
        found: list[int] = []

        def _cb(hwnd: int, _lp: int) -> bool:
            if u32.IsWindowVisible(hwnd):
                n = u32.GetWindowTextLengthW(hwnd)
                if n > 0:
                    buf = ctypes.create_unicode_buffer(n + 1)
                    u32.GetWindowTextW(hwnd, buf, n + 1)
                    if "全视之眼" in buf.value or "ALL-SEEING EYE" in buf.value:
                        found.append(hwnd)
            return True

        u32.EnumWindows(WNDENUMPROC(_cb), 0)
        if found:
            for hwnd in found:
                if h_big:
                    u32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, h_big)
                if h_small:
                    u32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, h_small)
            stamped = True
            break
        time.sleep(0.25)
    return stamped


def open_native_app_window() -> None:
    browser = _find_app_shell_browser()
    if browser:
        profile_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "AllSeeingEye" / "app_window_profile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(browser),
            f"--app={URL}",
            f"--user-data-dir={profile_dir}",
            "--window-size=1260,820",
            "--disable-features=msEdgeSidebarV2",
        ]
        try:
            subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) if os.name == "nt" else 0,
            )
            _stamp_native_taskbar_icon(timeout_seconds=6.0)
            return
        except Exception:
            pass
    webbrowser.open(URL)


def main() -> None:
    # 1. Always ensure both local harnesses (Antigravity + Codex) are started
    try:
        ensure_harnesses_running("both")
    except Exception:
        pass

    # 2. Start silent background monitor + game-aware notification daemon if not already running
    if not is_server_up():
        cli_path = ROOT_DIR / "core" / "cli.py"
        exe = Path(sys.executable)
        pythonw = exe.with_name("pythonw.exe")
        runner = str(pythonw if pythonw.exists() else exe)

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        runtime_dir = ROOT_DIR / ".runtime"
        runtime_dir.mkdir(parents=True, exist_ok=True)
        log_file = (runtime_dir / "dashboard.log").open("a", encoding="utf-8")

        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        subprocess.Popen(
            [runner, str(cli_path), "dashboard", "--host", HOST, "--port", str(PORT), "--no-browser", "--no-auto-launch"],
            cwd=str(ROOT_DIR),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log_file,
            stderr=log_file,
            creationflags=flags,
        )

        deadline = time.time() + 6.0
        while time.time() < deadline:
            if is_server_up():
                break
            time.sleep(0.2)

    # 3. Open as standalone iOS 12 style desktop app window
    open_native_app_window()


if __name__ == "__main__":
    main()
