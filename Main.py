"""TWEAK / CONTROL — Ultimate Windows Gaming Tweaker (Main Entry Point).

Ein einzelnes Fenster, eine Oberfläche: die App startet direkt im Hauptfenster
mit eingebauter Splash-Animation — kein zweites Fenster, kein WebView-Shell.
"""
from __future__ import annotations

import os
import sys
import time
import traceback
from typing import Dict, List, Optional, Tuple

import customtkinter as ctk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules import native_anim
from modules import system_utils as su
from modules import theme as T
from modules.backup_restore import BackupRestorePage
from modules.background_apps import BackgroundAppsPage
from modules.cpu_optimizer import CpuOptimizerPage
from modules.fps_boost import FpsBoostPage
from modules.gpu_optimizer import GpuOptimizerPage
from modules.network_optimizer import NetworkOptimizerPage
from modules.override_dashboard import DashboardPage
from modules.page_base import PageBase
from modules.potato_graphics import PotatoGraphicsPage

from modules.ram_optimizer import RamOptimizerPage
from modules.settings import SettingsPage
from modules.startup_manager import StartupManagerPage
from modules.windows_tweaks import WindowsTweaksPage

NAV_ITEMS: List[Tuple[str, str, type]] = [
    ("dashboard", "Übersicht", DashboardPage),
    ("fps_boost", "FPS Boost", FpsBoostPage),
    ("potato_graphics", "Potato Graphics", PotatoGraphicsPage),
    ("cpu_optimizer", "CPU Optimizer", CpuOptimizerPage),
    ("ram_optimizer", "RAM Optimizer", RamOptimizerPage),
    ("gpu_optimizer", "GPU Optimizer", GpuOptimizerPage),
    ("background_apps", "Background Apps", BackgroundAppsPage),
    ("startup_manager", "Startup Manager", StartupManagerPage),
    ("windows_tweaks", "Windows Tweaks", WindowsTweaksPage),
    ("network_optimizer", "Network Optimizer", NetworkOptimizerPage),
    ("backup_restore", "Backup & Restore", BackupRestorePage),
    ("settings", "Einstellungen", SettingsPage),
]


class TweakControlApp(ctk.CTk):
    NAV_ICONS = {
        "dashboard": "◉", "fps_boost": "⚡", "potato_graphics": "▦",
        "cpu_optimizer": "◈", "ram_optimizer": "▤", "gpu_optimizer": "▣",
        "background_apps": "▦", "startup_manager": "▶", "windows_tweaks": "⚙",
        "network_optimizer": "≈", "backup_restore": "⌂", "settings": "✦",
    }

    def __init__(self, initial_page: str = "dashboard") -> None:
        super().__init__()

        T.apply_dark_mode()
        self.title("OVERRIDE · TWEAK / CONTROL")
        self.geometry("1280x850")
        self.minsize(1080, 680)
        self.configure(fg_color=T.BG)

        asset_root = getattr(sys, "_MEIPASS", BASE_DIR)
        ico_path = os.path.join(asset_root, "assets", "icons", "tweak_control.ico")
        if os.path.exists(ico_path) and su.is_windows():
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content()

        self.active_key: Optional[str] = None
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # DWM-Optik (dunkle Titelleiste, feiner Rahmen) im selben Fenster
        self.after(50, lambda: native_anim.style_root_window(
            self, dark_mode=True, border_hex=T.BORDER))
        self.after(80, lambda: self.select_page(
            initial_page if initial_page in self.nav_buttons else "dashboard"))

    # ---- Sidebar ------------------------------------------------------------
    def _build_sidebar(self) -> None:
        self.sidebar = ctk.CTkFrame(
            self, width=250, fg_color=T.SIDEBAR, corner_radius=0,
            border_width=1, border_color=T.BORDER)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        brand_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_box.pack(fill="x", padx=18, pady=(20, 16))
        self.logo_lbl = ctk.CTkLabel(brand_box, text="ϟ", width=40, height=40,
                                     corner_radius=9, fg_color=T.ACCENT,
                                     text_color=T.ACCENT_TEXT, font=T.font(26, "bold"))
        self.logo_lbl.pack(side="left", padx=(0, 10))
        name_box = ctk.CTkFrame(brand_box, fg_color="transparent")
        name_box.pack(side="left")
        ctk.CTkLabel(name_box, text="OVERRIDE.", height=20, font=T.font(17, "bold"),
                     text_color=T.TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(name_box, text="TWEAK CONSOLE", height=17, font=T.mono(12),
                     text_color=T.MUTED, anchor="w").pack(fill="x")
        self._logo_pulse()

        ctk.CTkLabel(self.sidebar, text="WORKSPACE", font=T.mono(12),
                     text_color=T.MUTED, height=20).pack(anchor="w", padx=22, pady=(3, 5))

        self.nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", corner_radius=0)
        self.nav_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        self.page_hosts: Dict[str, ctk.CTkFrame] = {}
        self.pages: Dict[str, ctk.CTkBaseClass] = {}

        for key, label, _cls in NAV_ITEMS:
            btn = ctk.CTkButton(
                self.nav_frame, text=f" {self.NAV_ICONS.get(key, '·')}   {label}",
                anchor="w", height=34, corner_radius=8, fg_color="transparent",
                hover_color=T.HOVER, text_color=T.MUTED, font=T.font(13, "normal"),
                command=lambda k=key: self.select_page(k))
            btn.pack(fill="x", padx=(8, 0), pady=2)
            self.nav_buttons[key] = btn

        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.pack(fill="x", padx=18, pady=(6, 14))
        ctk.CTkLabel(
            footer,
            text=f"v{su.APP_VERSION} · {'Admin' if su.is_admin() else 'Standardmodus'}",
            font=T.font(11), text_color=T.MUTED, anchor="w").pack(fill="x")

    def _logo_pulse(self) -> None:
        """Sanftes Pulsieren des Logos über Farbmischung (CPU-schonend, 1 Hz)."""
        try:
            phase = getattr(self, "_logo_phase", 0.0)
            phase = 0.0 if phase >= 1.0 else phase + 0.25
            self._logo_phase = phase
            color = T.blend_hex(T.ACCENT, T.ACCENT_HOVER,
                                abs(phase - 0.5) * 2)
            self.logo_lbl.configure(fg_color=color)
            self.after(2000, self._logo_pulse)
        except Exception:
            pass

    # ---- Content ------------------------------------------------------------
    def _build_content(self) -> None:
        self.content_shell = ctk.CTkFrame(self, fg_color=T.BG, corner_radius=0)
        self.content_shell.grid(row=0, column=1, sticky="nsew")
        self.content_shell.grid_rowconfigure(0, weight=0)
        self.content_shell.grid_rowconfigure(1, weight=1)
        self.content_shell.grid_columnconfigure(0, weight=1)

        topbar = ctk.CTkFrame(self.content_shell, height=54, fg_color=T.SIDEBAR,
                              corner_radius=0, border_width=1, border_color=T.BORDER)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.pack_propagate(False)
        self.breadcrumb = ctk.CTkLabel(topbar, text="", font=T.font(14), text_color=T.MUTED)
        self.breadcrumb.pack(side="left", padx=26)
        ctk.CTkLabel(topbar, text="●  Lokal", fg_color=T.CARD_ALT, corner_radius=10,
                     width=84, height=26, font=T.font(12, "bold"),
                     text_color=T.SUCCESS).pack(side="right", padx=26)

        self.content_area = ctk.CTkFrame(self.content_shell, fg_color=T.BG, corner_radius=0)
        self.content_area.grid(row=1, column=0, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

    # ---- Navigation ----------------------------------------------------------
    def _ensure_page_built(self, key: str) -> None:
        if key in self.page_hosts:
            return
        host = ctk.CTkFrame(self.content_area, fg_color=T.BG, corner_radius=0)
        host.grid_rowconfigure(0, weight=1)
        host.grid_columnconfigure(0, weight=1)
        self.page_hosts[key] = host
        page_cls = dict((k, cls) for k, _, cls in NAV_ITEMS)[key]
        try:
            page = page_cls(host, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page
        except Exception as exc:
            err_card = T.make_card(host)
            err_card.pack(fill="x", padx=28, pady=28)
            ctk.CTkLabel(err_card, text=f"Ansicht '{key}' konnte nicht geladen werden: {exc}",
                         font=T.font(13, "bold"), text_color=T.DANGER,
                         anchor="w").pack(fill="x", padx=18, pady=(16, 6))
            ctk.CTkLabel(err_card, text=traceback.format_exc(), font=T.font(11),
                         text_color=T.MUTED, justify="left",
                         anchor="w").pack(fill="x", padx=18, pady=(0, 16))

    def select_page(self, key: str) -> None:
        if key not in self.nav_buttons or key == self.active_key:
            return

        previous = self.active_key
        if previous is not None:
            on_hide = getattr(self.pages.get(previous), "on_hide", None)
            if on_hide:
                on_hide()
            self.page_hosts[previous].grid_remove()
            self.nav_buttons[previous].configure(fg_color="transparent", hover_color=T.HOVER,
                                                 text_color=T.MUTED, border_width=0)

        self.active_key = key
        self.nav_buttons[key].configure(fg_color=T.ACCENT_DIM, hover_color=T.ACCENT_DIM,
                                        text_color=T.ACCENT, border_width=1,
                                        border_color="#563c22")
        title = next(label for k, label, _ in NAV_ITEMS if k == key)
        self.breadcrumb.configure(text=f"Workspace  /  {title}")
        self._ensure_page_built(key)
        self.page_hosts[key].grid(row=0, column=0, sticky="nsew")
        page = self.pages.get(key)
        if page is not None:
            self.after_idle(lambda: self._safe_on_show(page, key))

    def _safe_on_show(self, page, key: str) -> None:
        if self.active_key != key:
            return
        try:
            page.on_show()
        except Exception:
            pass

    def _on_close(self) -> None:
        native_anim.stop_native()
        self.destroy()


# ---- Splash im SELBEN Fenster (kein zweites Fenster!) ---------------------------

class InWindowSplash(ctk.CTkToplevel):
    """Zeichnet einen Ladebalken direkt über das Hauptfenster — kein eigenes Fenster.

    Toplevel mit overrideredirect wirkt wie ein Overlay des Hauptfensters;
    alternativ läuft die native C-DLL (tc_anim.dll), falls gebaut.
    """

    def __init__(self, master) -> None:
        super().__init__(master)
        self.overrideredirect(True)
        self.configure(fg_color=T.BG)
        self.lift()
        self.attributes("-topmost", True)
        master.update_idletasks()
        x, y, w, h = master.winfo_rootx(), master.winfo_rooty(), 1280, 850
        try:
            h = master.winfo_height() or 850
            w = master.winfo_width() or 1280
        except Exception:
            pass
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.grid(row=0, column=0)
        ctk.CTkLabel(center, text="ϟ", width=56, height=56, corner_radius=12,
                     fg_color=T.ACCENT, text_color=T.ACCENT_TEXT,
                     font=T.font(34, "bold")).pack()
        ctk.CTkLabel(center, text="OVERRIDE · TWEAK / CONTROL", font=T.font(15, "bold"),
                     text_color=T.TEXT).pack(pady=(14, 2))
        ctk.CTkLabel(center, text="System wird analysiert …", font=T.mono(11),
                     text_color=T.MUTED).pack()
        self.bar = ctk.CTkProgressBar(self, width=w - 160, progress_color=T.ACCENT,
                                      fg_color=T.CARD_ALT, height=8, corner_radius=6)
        self.bar.set(0.0)
        self.bar.place(relx=0.5, rely=1.0, anchor="s", y=-90)
        self._progress = 0.0
        self._animate()

    def _animate(self) -> None:
        def step() -> None:
            self._progress = min(1.0, self._progress + 0.04)
            eased = 1 - (1 - self._progress) ** 3
            self.bar.set(eased)
            native_anim.set_progress(eased)
            if self._progress < 1.0:
                self.after(24, step)
            else:
                self._finish()
        step()

    def _finish(self) -> None:
        try:
            self.attributes("-alpha", 0.0)
        except Exception:
            pass
        self.destroy()


def main() -> None:
    try:
        su.get_backups_dir()
        app = TweakControlApp()
        splash = InWindowSplash(app)
        native_anim.start_native_splash(app.winfo_id(), 1400) if su.is_windows() else None
        app.after(1600, lambda: (splash._finish() if splash.winfo_exists() else None))
        app.mainloop()
    except Exception:
        err_text = traceback.format_exc()
        try:
            log_path = os.path.join(su.get_backups_dir(), "crash.log")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"\n--- Crash {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n{err_text}\n")
        except Exception:
            pass
        try:
            import tkinter as tk
            from tkinter import messagebox

            r = tk.Tk()
            r.withdraw()
            messagebox.showerror("TWEAK / CONTROL — Startfehler",
                                 f"Die Anwendung ist auf einen Fehler gestossen:\n\n{err_text[:600]}")
            r.destroy()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
