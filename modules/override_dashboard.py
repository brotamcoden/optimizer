"""Dashboard — Live-Übersicht: CPU, RAM, GPU, Energieplan, Prozesse."""
from __future__ import annotations

from typing import Dict, List

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class DashboardPage(PageBase):
    page_title = "Übersicht"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header(
            "Übersicht",
            f"{su.windows_edition()} · {su.cpu_info().get('name', '')}")
        self._stat_labels: Dict[str, ctk.CTkLabel] = {}
        self._bars: Dict[str, ctk.CTkProgressBar] = {}
        self._build_top_row()
        self._build_cpu_row()
        self._build_process_card()
        self._build_action_row()
        self.after(400, self._tick)

    # ------------------------------------------------------------------
    def _build_top_row(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(14, 0))
        for i in range(4):
            row.grid_columnconfigure(i, weight=1, uniform="stat")
        specs = [
            ("cpu", "CPU-Auslastung", T.CHART_CPU),
            ("ram", "RAM-Belegung", T.CHART_RAM),
            ("procs", "Prozesse", T.TEXT),
            ("power", "Energieplan", T.SUCCESS),
        ]
        self._tiles: Dict[str, ctk.CTkFrame] = {}
        for i, (key, label, color) in enumerate(specs):
            tile, val_lbl = T.stat_tile(row, label, color=color)
            tile.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            self._tiles[key] = tile
            self._stat_labels[key] = val_lbl

    def _build_cpu_row(self) -> None:
        card = self.add_card("System-Monitor", "Live-Messwerte der aktuellen Sitzung")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=(4, 16))
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_columnconfigure(1, weight=1)

        for col, (key, label, color) in enumerate([
            ("cpu_bar", "CPU", T.CHART_CPU),
            ("ram_bar", "RAM", T.CHART_RAM),
        ]):
            box = ctk.CTkFrame(inner, fg_color="transparent")
            box.grid(row=0, column=col, sticky="ew", padx=(0, 14) if col == 0 else (14, 0))
            ctk.CTkLabel(box, text=label, font=T.font(11, "bold"),
                         text_color=T.MUTED, anchor="w").pack(anchor="w")
            bar = ctk.CTkProgressBar(box, progress_color=color, height=10, corner_radius=6)
            bar.set(0)
            bar.pack(fill="x", pady=(6, 2))
            self._bars[key] = bar
            ctk.CTkLabel(box, text="—", font=T.font(11), text_color=T.MUTED,
                         anchor="w").pack(anchor="w")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(fill="x", padx=18, pady=(0, 14))
        self.gpu_lbl = ctk.CTkLabel(info, text=f"GPU  ·  {su.gpu_name()}",
                                    font=T.font(12), text_color=T.TEXT_SOFT, anchor="w")
        self.gpu_lbl.pack(anchor="w")
        self.scheme_lbl = ctk.CTkLabel(info, text=f"Energieplan  ·  {su.active_power_scheme()}",
                                       font=T.font(12), text_color=T.TEXT_SOFT, anchor="w")
        self.scheme_lbl.pack(anchor="w", pady=(2, 0))

    def _build_process_card(self) -> None:
        card = self.add_card("Top-Prozesse", "CPU- und RAM-Verbrauch der letzten Sekunde")
        self.proc_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.proc_frame.pack(fill="x", padx=18, pady=(2, 14))

    def _build_action_row(self) -> None:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(6, 22))
        T.primary_button(row, "⚡ Jetzt optimieren",
                         lambda: self.app.select_page("fps_boost")).pack(side="left")
        T.ghost_button(row, "🧹 Hintergrund bereinigen", self._quick_cleanup).pack(
            side="left", padx=10)
        T.ghost_button(row, "Task-Manager öffnen", su.open_task_manager).pack(
            side="left", padx=10)
        if not su.is_admin():
            T.ghost_button(row, "Als Admin neu starten", self._elevate).pack(side="left", padx=10)

    # ------------------------------------------------------------------
    def _tick(self) -> None:
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            vm = psutil.virtual_memory()
            procs = len(psutil.pids())
            self._stat_labels["cpu"].configure(text=f"{cpu:.0f}%")
            self._stat_labels["ram"].configure(
                text=f"{vm.used / (1024 ** 3):.1f} / {vm.total / (1024 ** 3):.0f} GB")
            self._stat_labels["procs"].configure(text=str(procs))
            self._bars["cpu_bar"].set(min(cpu / 100.0, 1.0))
            self._bars["ram_bar"].set(min(vm.percent / 100.0, 1.0))
        except Exception:
            pass
        self.after(1000, self._tick)

    def refresh_processes(self) -> None:
        for child in self.proc_frame.winfo_children():
            child.destroy()
        rows = su.top_processes(limit=8, by_cpu=True)
        header_cols = [("Prozess", 0, "w"), ("CPU %", 1, "e"), ("RAM", 2, "e")]
        for text, col, anchor in header_cols:
            ctk.CTkLabel(self.proc_frame, text=text, font=T.font(10, "bold"),
                         text_color=T.MUTED, anchor=anchor).grid(
                row=0, column=col, sticky="ew", padx=4)
        self.proc_frame.grid_columnconfigure(0, weight=1)
        self.proc_frame.grid_columnconfigure(1, weight=0, minsize=80)
        self.proc_frame.grid_columnconfigure(2, weight=0, minsize=100)
        for i, (name, cpu, mem) in enumerate(rows, start=1):
            ctk.CTkLabel(self.proc_frame, text=name[:38], font=T.font(12),
                         text_color=T.TEXT_SOFT, anchor="w").grid(
                row=i, column=0, sticky="ew", padx=4, pady=1)
            ctk.CTkLabel(self.proc_frame, text=f"{cpu:.1f}%", font=T.font(12),
                         text_color=T.CHART_CPU).grid(row=i, column=1, padx=4, pady=1)
            ctk.CTkLabel(self.proc_frame, text=f"{mem:.0f} MB", font=T.font(12),
                         text_color=T.CHART_RAM).grid(row=i, column=2, padx=4, pady=1)

    def _quick_cleanup(self) -> None:
        killed, msgs = su.cleanup_background_processes()
        removed, freed = su.clean_temp_files()
        ctk.CTkLabel(self, text="", fg_color="transparent")  # noop für Layout-Ruhe
        dialog = ctk.CTkToplevel(self)
        dialog.title("Bereinigung abgeschlossen")
        dialog.configure(fg_color=T.CARD)
        dialog.geometry("460x260")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="✓ Bereinigung abgeschlossen",
                     font=T.font(16, "bold"), text_color=T.SUCCESS).pack(pady=(24, 8))
        summary = (f"{killed} Hintergrund-Apps beendet\n"
                   f"{removed} Temp-Dateien entfernt ({freed} MB freigegeben)")
        ctk.CTkLabel(dialog, text=summary, font=T.font(12), text_color=T.TEXT_SOFT,
                     justify="left").pack(pady=6)
        T.primary_button(dialog, "OK", dialog.destroy).pack(pady=14)

    def _elevate(self) -> None:
        if self.confirm_dialog("Als Administrator starten",
                               "Die App wird neu gestartet und fragt nach Adminrechten."):
            su.elevate_self()

    def on_show(self) -> None:
        super().on_show()
        self.refresh_processes()
        self._stat_labels["power"].configure(text=su.active_power_scheme())
