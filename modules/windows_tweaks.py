"""Windows Tweaks — erklärte, umkehrbare Gaming-Einstellungen."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class WindowsTweaksPage(PageBase):
    page_title = "Windows Tweaks"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Windows Tweaks",
                          "Jede Änderung ist erklärt, umkehrbar und wird vorab gesichert")

        self.log = self.add_log(height=140)
        self.log_msg(self.log, "Bereit — Tweaks anwenden oder zurücksetzen.")

        tweaks = [
            ("Visuelle Effekte auf Performance",
             "Deaktiviert Animationen und Effekte des Fenstersystems für spürbar flüssigere Bedienung.",
             lambda: self._run(su.apply_visual_effects_performance())),
            ("Transparenz deaktivieren",
             "Acryl- und Blur-Effekte aus — entlastet GPU und CPU im Desktop.",
             lambda: self._run(su.apply_disable_transparency())),
            ("Netzwerk-Drosselung aus + Systemreaktivität 100",
             "Multimedia-Systemprofil: keine Hintergrund-Drosselung, volle Reaktivität (Admin).",
             self._net_throttle),
            ("TCP-Latenz-Tweaks (Nagle aus)",
             "TcpAckFrequency=1, TCPNoDelay=1 — weniger Verzögerung in Online-Spielen (Admin).",
             self._net_latency),
            ("Spiel-Priorität erhöhen",
             "GPU/CPU-Priorität der Aufgabenkategorie 'Games' auf Maximum (Admin).",
             self._game_prio),
            ("Windows-Optik zurücksetzen",
             "Stellt Standard-Visuelleffekte und Transparenz wieder her.",
             lambda: self._run(su.restore_visual_defaults())),
        ]
        for title, desc, cmd in tweaks:
            card = self.add_card()
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.pack(fill="x", padx=18, pady=(12, 2))
            ctk.CTkLabel(head, text=title, font=T.font(13, "bold"),
                         text_color=T.TEXT, anchor="w").pack(side="left", fill="x", expand=True)
            T.ghost_button(head, "Anwenden", cmd).pack(side="right")
            ctk.CTkLabel(card, text=desc, font=T.font(11), text_color=T.MUTED,
                         anchor="w", justify="left", wraplength=700).pack(
                fill="x", padx=18, pady=(0, 12))

        backup_row = ctk.CTkFrame(self, fg_color="transparent")
        backup_row.pack(fill="x", padx=28, pady=(10, 22))
        T.ghost_button(backup_row, "Registry der Tweaks sichern (.reg)", self._backup_reg).pack(
            side="left")

    def _run(self, fn) -> None:
        ok, msg = fn()
        self.log_msg(self.log, msg)

    def _net_throttle(self) -> None:
        ok, msg = su.apply_network_throttling_off()
        self.log_msg(self.log, msg)

    def _net_latency(self) -> None:
        ok, msg = su.apply_network_latency_tweaks()
        self.log_msg(self.log, msg)

    def _game_prio(self) -> None:
        ok, msg = su.apply_game_priority_boost()
        self.log_msg(self.log, msg)

    def _backup_reg(self) -> None:
        if not self.is_windows:
            self.log_msg(self.log, "Nur unter Windows verfügbar.")
            return
        path = su.backup_registry_tweaks()
        self.log_msg(self.log,
                     f"Registry-Backup erstellt: {path}" if path else
                     "Backup fehlgeschlagen (Admin-Rechte prüfen).")
