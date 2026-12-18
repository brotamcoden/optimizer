"""Startup Manager — echte Autostart-Analyse (Registry + Startup-Ordner)."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class StartupManagerPage(PageBase):
    page_title = "Startup Manager"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Startup Manager",
                          "Programme, die mit Windows starten — jedes Element kostet Boot-Zeit")

        act = self.add_card("Autostart-Einträge")
        arow = ctk.CTkFrame(act, fg_color="transparent")
        arow.pack(fill="x", padx=18, pady=(4, 14))
        T.ghost_button(arow, "Liste aktualisieren", self.refresh).pack(side="left")
        self.count_lbl = ctk.CTkLabel(arow, text="", font=T.font(12), text_color=T.MUTED)
        self.count_lbl.pack(side="left", padx=12)
        self.result_lbl = ctk.CTkLabel(act, text="", font=T.font(12), text_color=T.SUCCESS,
                                       anchor="w")
        self.result_lbl.pack(fill="x", padx=18, pady=(0, 14))
        self.frame = ctk.CTkFrame(act, fg_color="transparent")
        self.frame.pack(fill="x", padx=18, pady=(0, 14))

        tips = self.add_card("Tipp")
        ctk.CTkLabel(tips,
                     text="Deaktiviere Messenger, Updater und Launcher im Autostart — "
                          "sie starten dann weiterhin manuell, aber nicht mehr mit Windows.",
                     font=T.font(12), text_color=T.TEXT_SOFT, wraplength=760,
                     justify="left", anchor="w").pack(fill="x", padx=18, pady=(2, 12))

    def refresh(self) -> None:
        for child in self.frame.winfo_children():
            child.destroy()
        entries = su.list_startup_entries()
        self.count_lbl.configure(text=f"{len(entries)} Einträge gefunden")
        for e in entries:
            row = ctk.CTkFrame(self.frame, fg_color=T.CARD_ALT, corner_radius=8)
            row.pack(fill="x", pady=3)
            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=12, pady=8)
            left = ctk.CTkFrame(inner, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(left, text=e["name"], font=T.font(12, "bold"),
                         text_color=T.TEXT, anchor="w").pack(anchor="w")
            cmd = e["command"] if len(e["command"]) < 90 else e["command"][:87] + "…"
            ctk.CTkLabel(left, text=f"[{e['source']}]  {cmd}", font=T.font(10),
                         text_color=T.MUTED, anchor="w").pack(anchor="w")
            if e["source"] in ("HKCU", "HKLM"):
                ctk.CTkButton(inner, text="Deaktivieren", width=90, height=26,
                              corner_radius=6, fg_color=T.DANGER_DIM, hover_color="#4a1c1c",
                              text_color=T.DANGER, font=T.font(10),
                              command=lambda e=e: self._disable(e)).pack(side="right")

    def _disable(self, entry: dict) -> None:
        hkcu = entry["source"] == "HKCU"
        if entry["source"] == "HKLM" and not self.is_admin:
            self.result_lbl.configure(
                text="HKLM-Einträge benötigen Administratorrechte.",
                text_color=T.WARNING)
            return
        ok, msg = su.disable_startup_entry(hkcu, entry["name"])
        self.result_lbl.configure(text=msg, text_color=T.SUCCESS if ok else T.DANGER)
        self.refresh()

    def on_show(self) -> None:
        super().on_show()
        self.refresh()
