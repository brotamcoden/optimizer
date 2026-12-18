"""Potato Graphics — Fortnite GameUserSettings.ini Optimierung mit Backup."""
from __future__ import annotations

from typing import Optional

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class PotatoGraphicsPage(PageBase):
    page_title = "Potato Graphics"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Potato Graphics",
                          "Sichere Fortnite-Optimierung: niedrige Details, kleines Auflösungsfenster, FPS-Limit")

        cfg = su.fortnite_config_path()
        info = self.add_card("Konfigurationsdatei")
        status_text = (f"Gefunden: {cfg}" if cfg else
                       "GameUserSettings.ini nicht gefunden — Fortnite mindestens einmal starten.")
        ctk.CTkLabel(info, text=status_text, font=T.font(11), text_color=T.TEXT_SOFT,
                     wraplength=760, justify="left", anchor="w").pack(fill="x", padx=18, pady=(2, 10))

        opt = self.add_card("Einstellungen")
        grid = ctk.CTkFrame(opt, fg_color="transparent")
        grid.pack(fill="x", padx=18, pady=(2, 14))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(grid, text="Auflösung", font=T.font(12), text_color=T.TEXT_SOFT,
                     anchor="w").grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.res_var = ctk.StringVar(value="1280x720")
        ctk.CTkOptionMenu(grid, values=["960x540", "1280x720", "1600x900", "1920x1080"],
                          variable=self.res_var, fg_color=T.CARD_ALT, button_color=T.HOVER,
                          button_hover_color=T.BORDER, text_color=T.TEXT,
                          font=T.font(12)).grid(row=1, column=0, sticky="ew", padx=(0, 10))

        ctk.CTkLabel(grid, text="FPS-Limit", font=T.font(12), text_color=T.TEXT_SOFT,
                     anchor="w").grid(row=0, column=1, sticky="w")
        self.fps_var = ctk.StringVar(value="60")
        ctk.CTkOptionMenu(grid, values=["30", "60", "120", "144", "240"],
                          variable=self.fps_var, fg_color=T.CARD_ALT, button_color=T.HOVER,
                          button_hover_color=T.BORDER, text_color=T.TEXT,
                          font=T.font(12)).grid(row=1, column=1, sticky="ew")

        actions = ctk.CTkFrame(opt, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(0, 16))
        T.primary_button(actions, "Potato-Grafik anwenden", self._apply).pack(side="left")
        T.ghost_button(actions, "Backup-Ordner öffnen", self._open_backups).pack(side="left", padx=10)

        self.log = self.add_log()
        self.log_msg(self.log, "Bereit — vor jeder Änderung wird automatisch ein Backup erstellt.")

    def _apply(self) -> None:
        if not self.is_windows:
            self.log_msg(self.log, "Nur unter Windows verfügbar.")
            return
        if not self.confirm_dialog(
                "Potato-Grafik anwenden",
                "Deine aktuelle Fortnite-Grafikkonfiguration wird gesichert und ersetzt. "
                "Fortnite muss dazu geschlossen sein. Fortfahren?"):
            return
        ok, msg = su.apply_potato_graphics(self.res_var.get(), int(self.fps_var.get()))
        self.log_msg(self.log, msg)

    def _open_backups(self) -> None:
        import subprocess
        import sys
        path = su.get_backups_dir()
        if self.is_windows:
            subprocess.Popen(["explorer", path])
        else:
            self.log_msg(self.log, f"Backup-Ordner: {path}")
