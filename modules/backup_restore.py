"""Backup & Restore — Sicherung und Wiederherstellung der Tweaks."""
from __future__ import annotations

import os

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class BackupRestorePage(PageBase):
    page_title = "Backup & Restore"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Backup & Restore",
                          "Zeitgestempelte Sicherungen aller durchgeführten Änderungen")

        backup_card = self.add_card("Backup erstellen")
        brow = ctk.CTkFrame(backup_card, fg_color="transparent")
        brow.pack(fill="x", padx=18, pady=(4, 8))
        T.primary_button(brow, "Registry-Tweaks sichern (.reg)", self._backup).pack(side="left")
        T.ghost_button(brow, "Backup-Ordner öffnen", self._open).pack(side="left", padx=10)
        self.backup_result = ctk.CTkLabel(backup_card, text="", font=T.font(12),
                                          text_color=T.SUCCESS, anchor="w", wraplength=760,
                                          justify="left")
        self.backup_result.pack(fill="x", padx=18, pady=(0, 14))

        list_card = self.add_card("Vorhandene Backups", su.get_backups_dir())
        self.frame = ctk.CTkFrame(list_card, fg_color="transparent")
        self.frame.pack(fill="both", expand=True, padx=18, pady=(2, 14))

        info = self.add_card("Wiederherstellen")
        ctk.CTkLabel(info,
                     text="Doppelklicke eine .reg-Datei im Backup-Ordner, um sie in die "
                          "Windows-Registrierung zurückzulesen. Fortnite-Ini-Backups einfach "
                          "zurückkopieren.",
                     font=T.font(12), text_color=T.TEXT_SOFT, wraplength=760,
                     justify="left", anchor="w").pack(fill="x", padx=18, pady=(2, 12))

    def _backup(self) -> None:
        if not self.is_windows:
            self.backup_result.configure(text="Nur unter Windows verfügbar.",
                                         text_color=T.WARNING)
            return
        path = su.backup_registry_tweaks()
        if path:
            self.backup_result.configure(text=f"✓ Gesichert: {os.path.basename(path)}",
                                         text_color=T.SUCCESS)
            self.refresh()
        else:
            self.backup_result.configure(text="Backup fehlgeschlagen.",
                                         text_color=T.DANGER)

    def _open(self) -> None:
        import subprocess
        if self.is_windows:
            subprocess.Popen(["explorer", su.get_backups_dir()])

    def refresh(self) -> None:
        for child in self.frame.winfo_children():
            child.destroy()
        backup_dir = su.get_backups_dir()
        files = sorted(
            (f for f in os.listdir(backup_dir)
             if os.path.isfile(os.path.join(backup_dir, f))),
            reverse=True)[:15]
        if not files:
            ctk.CTkLabel(self.frame, text="Noch keine Backups vorhanden.",
                         font=T.font(12), text_color=T.MUTED, anchor="w").pack(anchor="w")
            return
        for name in files:
            path = os.path.join(backup_dir, name)
            size_kb = os.path.getsize(path) / 1024
            row = ctk.CTkFrame(self.frame, fg_color=T.CARD_ALT, corner_radius=8)
            row.pack(fill="x", pady=3)
            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=12, pady=8)
            ctk.CTkLabel(inner, text=name, font=T.font(12), text_color=T.TEXT,
                         anchor="w").pack(side="left")
            ctk.CTkLabel(inner, text=f"{size_kb:.1f} KB", font=T.font(11),
                         text_color=T.MUTED).pack(side="right")

    def on_show(self) -> None:
        super().on_show()
        self.refresh()
