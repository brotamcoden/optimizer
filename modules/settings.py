"""Settings — Theme, Version, Systeminfos, Autostart-Optionen."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class SettingsPage(PageBase):
    page_title = "Einstellungen"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Einstellungen", "Erscheinungsbild, Systeminformationen und Modus")

        theme_card = self.add_card("Erscheinungsbild")
        trow = ctk.CTkFrame(theme_card, fg_color="transparent")
        trow.pack(fill="x", padx=18, pady=(4, 14))
        ctk.CTkLabel(trow, text="Design:", font=T.font(12), text_color=T.TEXT_SOFT).pack(side="left")
        self.mode_var = ctk.StringVar(value="Dark")
        menu = ctk.CTkOptionMenu(trow, values=["Dark", "Light"],
                                 variable=self.mode_var, command=self._change_mode,
                                 fg_color=T.CARD_ALT, button_color=T.HOVER,
                                 button_hover_color=T.BORDER, text_color=T.TEXT,
                                 font=T.font(12))
        menu.pack(side="left", padx=10)

        sys_card = self.add_card("Systeminformationen")
        sys_frame = ctk.CTkFrame(sys_card, fg_color="transparent")
        sys_frame.pack(fill="x", padx=18, pady=(2, 14))
        self._info_rows = {}
        for key, label in [
            ("os", "Betriebssystem"),
            ("cpu", "Prozessor"),
            ("ram", "Arbeitsspeicher"),
            ("gpu", "Grafikkarte"),
            ("power", "Energieplan"),
            ("version", "App-Version"),
            ("admin", "Modus"),
        ]:
            row = ctk.CTkFrame(sys_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=label, font=T.font(11, "bold"), text_color=T.MUTED,
                         width=140, anchor="w").pack(side="left")
            lbl = ctk.CTkLabel(row, text="—", font=T.font(12), text_color=T.TEXT_SOFT,
                               anchor="w")
            lbl.pack(side="left", fill="x", expand=True)
            self._info_rows[key] = lbl

        mode_card = self.add_card("Administratormodus",
                                  "Einige Tweaks (HKLM-Registry) benötigen Adminrechte")
        mrow = ctk.CTkFrame(mode_card, fg_color="transparent")
        mrow.pack(fill="x", padx=18, pady=(4, 14))
        if su.is_admin():
            T.status_pill(mrow, "✓ Läuft als Administrator", T.SUCCESS).pack(side="left")
        else:
            T.status_pill(mrow, "Standardmodus", T.WARNING).pack(side="left")
            T.primary_button(mrow, "Als Admin neu starten", self._elevate).pack(
                side="left", padx=12)
        self._fill_info()

    def _fill_info(self) -> None:
        info = su.cpu_info()
        ram = su.ram_info()
        self._info_rows["os"].configure(text=su.windows_edition())
        self._info_rows["cpu"].configure(
            text=f"{info.get('name', '?')} · {info.get('cores', '?')} Threads")
        self._info_rows["ram"].configure(
            text=f"{ram.get('total_gb', 0)} GB (Belegt {ram.get('percent', 0)}%)")
        self._info_rows["gpu"].configure(text=su.gpu_name())
        self._info_rows["power"].configure(text=su.active_power_scheme())
        self._info_rows["version"].configure(text=f"v{su.APP_VERSION}")
        self._info_rows["admin"].configure(
            text="Administrator" if su.is_admin() else "Standardbenutzer")

    def _change_mode(self, value: str) -> None:
        ctk.set_appearance_mode(value.lower())

    def _elevate(self) -> None:
        if self.confirm_dialog("Als Administrator starten",
                               "Die App wird neu gestartet und fragt nach Adminrechten."):
            su.elevate_self()
