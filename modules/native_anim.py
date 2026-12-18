"""TWEAK / CONTROL — Native C-Animations-Brücke (optionale tc_anim.dll)."""
from __future__ import annotations

import ctypes
import os
import platform
from typing import Any, Optional

_DLL: Optional[Any] = None
_loaded = False


def _candidates() -> list[str]:
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bundled = getattr(__import__("sys"), "_MEIPASS", base)
    name = "tc_anim.dll" if platform.system() == "Windows" else "libtc_anim.so"
    return [
        os.path.join(bundled, "native_c", name),
        os.path.join(base, "native_c", name),
    ]


def _load() -> Optional[Any]:
    global _DLL, _loaded
    if _loaded:
        return _DLL
    _loaded = True
    if platform.system() != "Windows":
        return None
    for path in _candidates():
        if os.path.exists(path):
            try:
                _DLL = ctypes.CDLL(path)
                _DLL.tc_anim_start.argtypes = [ctypes.c_void_p, ctypes.c_int]
                _DLL.tc_anim_stop.restype = None
                _DLL.tc_anim_set_progress.argtypes = [ctypes.c_double]
                _DLL.tc_anim_set_progress.restype = None
                return _DLL
            except Exception:
                _DLL = None
    return None


def is_native_active() -> bool:
    return _load() is not None


def start_native_splash(hwnd: int, duration_ms: int = 1400) -> bool:
    dll = _load()
    if not dll:
        return False
    try:
        dll.tc_anim_start(ctypes.c_void_p(hwnd), int(duration_ms))
        return True
    except Exception:
        return False


def stop_native() -> None:
    dll = _load()
    if dll:
        try:
            dll.tc_anim_stop()
        except Exception:
            pass


def set_progress(value: float) -> None:
    dll = _load()
    if dll:
        try:
            dll.tc_anim_set_progress(max(0.0, min(1.0, value)))
        except Exception:
            pass


def style_root_window(window, dark_mode: bool = True, border_hex: str = "#262c37") -> None:
    """Rahmenlose Windows-DWM-Optik: dunkle Titelleiste + feiner Rahmen."""
    if platform.system() != "Windows":
        return
    try:
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
    except Exception:
        return
    DWMWA_USE_IMMERSIVE_DARK_MODE = 20
    DWMWA_BORDER_COLOR = 34
    try:
        color = int(border_hex.lstrip("#"), 16)
        # COLORREF ist 0x00BBGGRR
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF
        colorref = (b << 16) | (g << 8) | r
        val = ctypes.c_int(1 if dark_mode else 0)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(val), ctypes.sizeof(val))
        val2 = ctypes.c_uint(colorref)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_BORDER_COLOR,
            ctypes.byref(val2), ctypes.sizeof(val2))
    except Exception:
        pass
