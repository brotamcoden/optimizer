"""Background Apps — Ressourcen-Manager mit Schutzliste."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class BackgroundAppsPage(PageBase):
    page_title = "Background Apps"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Background Apps",
                          "Beendet sichere, nicht benötigte Apps. System, Anti-Cheat und Spiele sind geschützt.")

        info = self.add_card("Schutz aktiv", accent=False)
        ctk.CTkLabel(info,
                     text="Geschützt: Windows-Systemprozesse, Sicherheitssoftware (Defender), "
                          "Audiodienste, Anti-Cheat (EAC, Vanguard, BE), Steam & Fortnite.",
                     font=T.font(12), text_color=T.TEXT_SOFT, wraplength=760,
                     justify="left", anchor="w").pack(fill="x", padx=18, pady=(2, 12))

        act = self.add_card("Bereinigung")
        arow = ctk.CTkFrame(act, fg_color="transparent")
        arow.pack(fill="x", padx=18, pady=(4, 14))
        T.primary_button(arow, "⚡ Nicht benötigte Apps beenden", self._cleanup).pack(side="left")
        T.ghost_button(arow, "Liste aktualisieren", self.refresh).pack(side="left", padx=10)
        T.ghost_button(arow, "Temp-Dateien löschen", self._clean_temp).pack(side="left", padx=10)
        self.result_lbl = ctk.CTkLabel(act, text="", font=T.font(12), text_color=T.SUCCESS,
                                       anchor="w", wraplength=760, justify="left")
        self.result_lbl.pack(fill="x", padx=18, pady=(0, 14))

        self.list_card = self.add_card("Laufende Hintergrund-Apps",
                                       "Kandidaten, die für Gaming beendet werden können")
        self.frame = ctk.CTkFrame(self.list_card, fg_color="transparent")
        self.frame.pack(fill="x", padx=18, pady=(2, 14))

    def _cleanup(self) -> None:
        killed, msgs = su.cleanup_background_processes()
        if killed:
            self.result_lbl.configure(
                text=f"✓ {killed} Apps beendet: {', '.join(msgs[:6])}",
                text_color=T.SUCCESS)
        elif msgs:
            self.result_lbl.configure(text="; ".join(msgs[:4]), text_color=T.WARNING)
        else:
            self.result_lbl.configure(text="Nichts zu beenden — System ist bereits schlank.",
                                      text_color=T.MUTED)
        self.refresh()

    def _clean_temp(self) -> None:
        removed, freed = su.clean_temp_files()
        self.result_lbl.configure(
            text=f"✓ {removed} Temp-Objekte entfernt · {freed} MB freigegeben",
            text_color=T.SUCCESS)

    def refresh(self) -> None:
        for child in self.frame.winfo_children():
            child.destroy()
        try:
            import psutil
        except Exception:
            return
        safe_names = {d["name"] for d in su.safe_cleanup_targets()}
        found = []
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                name = (p.info.get("name") or "").lower()
                if name in safe_names:
                    mem = p.info.get("memory_info")
                    found.append((name, p.info["pid"],
                                  (mem.rss / (1024 * 1024)) if mem else 0))
            except Exception:
                continue
        if not found:
            ctk.CTkLabel(self.frame, text="✓ Keine unnötigen Hintergrund-Apps aktiv.",
                         font=T.font(12), text_color=T.SUCCESS, anchor="w").pack(anchor="w")
            return
        for name, pid, mem in found[:12]:
            row = ctk.CTkFrame(self.frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=name, font=T.font(12), text_color=T.TEXT_SOFT,
                         anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=f"{mem:.0f} MB", font=T.font(12),
                         text_color=T.CHART_RAM).pack(side="left", padx=12)
            ctk.CTkButton(row, text="Beenden", width=70, height=24, corner_radius=6,
                          fg_color=T.DANGER_DIM, hover_color="#4a1c1c", text_color=T.DANGER,
                          font=T.font(10),
                          command=lambda p=pid, n=name: self._kill(p, n)).pack(side="right")

    def _kill(self, pid: int, name: str) -> None:
        ok, msg = su.kill_process(pid, name)
        self.result_lbl.configure(text=msg, text_color=T.SUCCESS if ok else T.DANGER)
        self.refresh()

    def on_show(self) -> None:
        super().on_show()
        self.refresh()
