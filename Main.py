"""TWEAK / CONTROL — Ultimate Windows Gaming Tweaker (Main Entry Point)."""
from __future__ import annotations

import os
import sys
import time
import traceback
from typing import Dict, List, Optional, Tuple

import customtkinter as ctk

# Ensure local modules resolve cleanly both from source and PyInstaller bundle
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules import native_anim
from modules import system_utils as su
from modules import theme as T
from modules.background_apps import BackgroundAppsPage
from modules.backup_restore import BackupRestorePage
from modules.cpu_optimizer import CpuOptimizerPage
from modules.override_dashboard import DashboardPage
from modules.fps_boost import FpsBoostPage
from modules.gpu_optimizer import GpuOptimizerPage
from modules.network_optimizer import NetworkOptimizerPage
from modules.potato_graphics import PotatoGraphicsPage
from modules.ram_optimizer import RamOptimizerPage
from modules.settings import SettingsPage
from modules.startup_manager import StartupManagerPage
from modules.windows_tweaks import WindowsTweaksPage


class TweakControlApp(ctk.CTk):
    def __init__(self, initial_page="dashboard"):
        super().__init__()

        ctk.set_appearance_mode("dark")
        self.title("OVERRIDE · TWEAK / CONTROL")
        self.geometry("1280x850")
        self.minsize(1080, 680)
        self.configure(fg_color=T.BG)

        # Optional ICO icon on Windows
        asset_root = getattr(sys, "_MEIPASS", BASE_DIR)
        ico_path = os.path.join(asset_root, "assets", "icons", "tweak_control.ico")
        if not os.path.exists(ico_path):
            ico_path = os.path.join(BASE_DIR, "assets", "icons", "tweak_control.ico")
        if os.path.exists(ico_path) and su.is_windows():
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass

        # Main 2-column layout: fixed left sidebar + dynamic page container
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Fixed Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            fg_color=T.SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=T.BORDER,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Brand header
        brand_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_box.pack(fill="x", padx=18, pady=(20, 16))
        ctk.CTkLabel(brand_box, text="ϟ", width=40, height=40, corner_radius=9,
                     fg_color=T.ACCENT, text_color=T.ACCENT_TEXT, font=T.font(26, "bold")).pack(side="left", padx=(0, 10))
        name_box = ctk.CTkFrame(brand_box, fg_color="transparent")
        name_box.pack(side="left")
        ctk.CTkLabel(name_box, text="OVERRIDE.", height=20, font=T.font(17, "bold"),
                     text_color=T.TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(name_box, text="TWEAK CONSOLE", height=17, font=("Consolas", 12),
                     text_color=T.MUTED, anchor="w").pack(fill="x")
        ctk.CTkLabel(self.sidebar, text="WORKSPACE", font=("Consolas", 12),
                     text_color=T.MUTED, height=20).pack(anchor="w", padx=22, pady=(3, 5))

        # Fixed Navigation Frame (all 12 tabs including Potato Graphics stay visible without clipping)
        self.nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", corner_radius=0)
        self.nav_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        self.nav_items: List[Tuple[str, str, type]] = [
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

        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        self.page_hosts: Dict[str, ctk.CTkFrame] = {}
        self.pages: Dict[str, ctk.CTkBaseClass] = {}

        for key, label, _cls in self.nav_items:
            btn = ctk.CTkButton(
                self.nav_frame,
                text=f"    {label}",
                anchor="w",
                height=34,
                corner_radius=8,
                fg_color="transparent",
                hover_color=T.HOVER,
                text_color=T.MUTED,
                font=T.font(13, "normal"),
                command=lambda k=key: self.select_page(k),
            )
            btn.pack(fill="x", padx=(8, 0), pady=2)
            self.nav_buttons[key] = btn

        # Footer Version / Mode Note
        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.pack(fill="x", padx=18, pady=(6, 14))
        self.footer_lbl = ctk.CTkLabel(
            footer,
            text=f"v{su.APP_VERSION} · {'Admin' if su.is_admin() else 'Standardmodus'}",
            font=T.font(11, "normal"),
            text_color=T.MUTED,
            anchor="w",
        )
        self.footer_lbl.pack(fill="x")

        # Main viewport: breadcrumb and the currently mapped page only.
        self.content_shell = ctk.CTkFrame(self, fg_color=T.BG, corner_radius=0)
        self.content_shell.grid(row=0, column=1, sticky="nsew")
        self.content_shell.grid_rowconfigure(0, weight=0)
        self.content_shell.grid_rowconfigure(1, weight=1)
        self.content_shell.grid_columnconfigure(0, weight=1)

        topbar = ctk.CTkFrame(self.content_shell, height=54, fg_color=T.SIDEBAR, corner_radius=0,
                              border_width=1, border_color=T.BORDER)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.pack_propagate(False)
        self.breadcrumb = ctk.CTkLabel(topbar, text="", font=T.font(14), text_color=T.MUTED)
        self.breadcrumb.pack(side="left", padx=26)
        ctk.CTkLabel(topbar, text="●  Lokal", fg_color=T.CARD_ALT, corner_radius=10,
                     width=84, height=26, font=T.font(12, "bold"), text_color=T.SUCCESS).pack(side="right", padx=26)

        self.content_area = ctk.CTkFrame(self.content_shell, fg_color=T.BG, corner_radius=0)
        self.content_area.grid(row=1, column=0, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

        self.active_key: Optional[str] = None
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.select_page(initial_page if initial_page in self.nav_buttons else "dashboard")

    def _on_background_c_build_done(self) -> None:
        # Used only by the explicit build action in Settings.
        if native_anim.is_native_active():
            native_anim.style_root_window(self, dark_mode=True, border_hex=T.BORDER)

    def _on_close(self) -> None:
        self.destroy()

    def _ensure_page_built(self, key: str) -> None:
        if key in self.page_hosts:
            return

        host = ctk.CTkFrame(self.content_area, fg_color=T.BG, corner_radius=0)
        host.grid_rowconfigure(0, weight=1)
        host.grid_columnconfigure(0, weight=1)
        self.page_hosts[key] = host

        page_cls = dict((k, cls) for k, _, cls in self.nav_items)[key]
        try:
            page = page_cls(host, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page
        except Exception as exc:
            err_card = T.make_card(host)
            err_card.pack(fill="x", padx=28, pady=28)
            ctk.CTkLabel(
                err_card,
                text=f"Ansicht '{key}' konnte nicht vollständig geladen werden: {exc}",
                font=T.font(13, "bold"),
                text_color=T.DANGER,
                anchor="w",
            ).pack(fill="x", padx=18, pady=(16, 6))
            ctk.CTkLabel(
                err_card,
                text=traceback.format_exc(),
                font=T.font(11, "normal"),
                text_color=T.MUTED,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=18, pady=(0, 16))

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
                                       text_color=T.ACCENT, border_width=1, border_color="#563c22")
        title = next(label for page_key, label, _cls in self.nav_items if page_key == key)
        self.breadcrumb.configure(text=f"Workspace  /  {title}")
        self._ensure_page_built(key)
        self.page_hosts[key].grid(row=0, column=0, sticky="nsew")
        page = self.pages.get(key)
        if hasattr(page, "on_show"):
            self.after_idle(lambda: self._safe_on_show(page) if self.active_key == key else None)

    def _safe_on_show(self, page: ctk.CTkBaseClass) -> None:
        try:
            page.on_show()
        except Exception:
            pass


def main() -> None:
    try:
        su.get_backups_dir()
        if len(sys.argv) == 3 and sys.argv[1] == "--native-page":
            app = TweakControlApp(sys.argv[2])
        elif su.is_windows():
            from modules.desktop_shell import run
            run()
            return
        else:
            app = TweakControlApp()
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
            messagebox.showerror(
                "TWEAK / CONTROL — Startfehler",
                f"Die Anwendung ist auf einen unerwarteten Fehler gestossen:\n\n{err_text[:600]}",
            )
            r.destroy()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
