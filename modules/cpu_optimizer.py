"""CPU Optimizer — Live-Auslastung, Top-Prozesse, Energieprofile."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class CpuOptimizerPage(PageBase):
    page_title = "CPU Optimizer"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        info = su.cpu_info()
        self.build_header("CPU Optimizer",
                          f"{info.get('name', '')} · {info.get('cores', '?')} Threads · {info.get('arch', '')}")

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(14, 0))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1, uniform="cpu")
        tile, self.load_lbl = T.stat_tile(row, "Auslastung", color=T.CHART_CPU)
        tile.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tile2, self.freq_lbl = T.stat_tile(row, "Taktrate", color=T.TEXT)
        tile2.grid(row=0, column=1, sticky="nsew", padx=10)
        tile3, self.proc_lbl = T.stat_tile(row, "Prozesse", color=T.INFO)
        tile3.grid(row=0, column=2, sticky="nsew")

        self.bar = ctk.CTkProgressBar(self, progress_color=T.CHART_CPU, height=10,
                                      corner_radius=6)
        self.bar.pack(fill="x", padx=28, pady=(14, 0))
        self.bar.set(0)

        card = self.add_card("Energieprofil", "Sichere Auswahl — keine Übertaktung")
        plan_row = ctk.CTkFrame(card, fg_color="transparent")
        plan_row.pack(fill="x", padx=18, pady=(4, 14))
        T.primary_button(plan_row, "Höchstleistung", lambda: self._set_plan("high")).pack(side="left")
        T.ghost_button(plan_row, "Ultimate Performance", lambda: self._set_plan("ultimate")).pack(
            side="left", padx=10)
        T.ghost_button(plan_row, "Ausbalanciert", lambda: self._set_plan("balanced")).pack(
            side="left", padx=10)
        self.plan_result = ctk.CTkLabel(card, text=f"Aktuell: {su.active_power_scheme()}",
                                        font=T.font(12), text_color=T.MUTED, anchor="w")
        self.plan_result.pack(fill="x", padx=18, pady=(0, 14))

        proc_card = self.add_card("Top-Prozesse (CPU)")
        self.proc_frame = ctk.CTkFrame(proc_card, fg_color="transparent")
        self.proc_frame.pack(fill="x", padx=18, pady=(2, 14))

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=28, pady=(6, 22))
        T.ghost_button(bottom, "Task-Manager öffnen", su.open_task_manager).pack(side="left")
        T.ghost_button(bottom, "Ressourcenmonitor öffnen", su.open_resource_monitor).pack(
            side="left", padx=10)

        self.after(300, self._tick)

    def _tick(self) -> None:
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=None)
            self.load_lbl.configure(text=f"{cpu:.0f}%")
            self.bar.set(min(cpu / 100.0, 1.0))
            freq = psutil.cpu_freq()
            if freq:
                self.freq_lbl.configure(text=f"{freq.current / 1000.0:.2f} GHz")
            self.proc_lbl.configure(text=str(len(psutil.pids())))
        except Exception:
            pass
        self.after(1000, self._tick)

    def _set_plan(self, key: str) -> None:
        ok, msg = su.set_power_scheme(key)
        self.plan_result.configure(
            text=(f"Aktuell: {su.active_power_scheme()}" if ok else msg),
            text_color=T.SUCCESS if ok else T.DANGER)

    def _kill_selected(self) -> None:
        sel = self.proc_frame._selected_pid if hasattr(self.proc_frame, "_selected_pid") else None
        if sel:
            ok, msg = su.kill_process(sel)
            self.plan_result.configure(text=msg,
                                       text_color=T.SUCCESS if ok else T.DANGER)

    def on_show(self) -> None:
        super().on_show()
        self.refresh_processes()

    def refresh_processes(self) -> None:
        for child in self.proc_frame.winfo_children():
            child.destroy()
        rows = su.top_processes(limit=10, by_cpu=True)
        for text, col in [("Prozess", 0), ("CPU %", 1), ("RAM", 2), ("", 3)]:
            ctk.CTkLabel(self.proc_frame, text=text, font=T.font(10, "bold"),
                         text_color=T.MUTED).grid(row=0, column=col, padx=4)
        self.proc_frame.grid_columnconfigure(0, weight=1)
        for i, (name, cpu, mem) in enumerate(rows, start=1):
            ctk.CTkLabel(self.proc_frame, text=name[:40], font=T.font(12),
                         text_color=T.TEXT_SOFT, anchor="w").grid(
                row=i, column=0, sticky="ew", padx=4, pady=1)
            ctk.CTkLabel(self.proc_frame, text=f"{cpu:.1f}%", font=T.font(12),
                         text_color=T.CHART_CPU).grid(row=i, column=1, padx=4)
            ctk.CTkLabel(self.proc_frame, text=f"{mem:.0f} MB", font=T.font(12),
                         text_color=T.CHART_RAM).grid(row=i, column=2, padx=4)
            pid = self._pid_for(name)
            if pid:
                ctk.CTkButton(self.proc_frame, text="Beenden", width=70, height=24,
                              corner_radius=6, fg_color=T.DANGER_DIM, hover_color="#4a1c1c",
                              text_color=T.DANGER, font=T.font(10),
                              command=lambda p=pid, n=name: self._kill(p, n)).grid(
                    row=i, column=3, padx=4)

    def _pid_for(self, name: str) -> int | None:
        try:
            import psutil
            for p in psutil.process_iter(["pid", "name"]):
                if p.info.get("name") == name:
                    return p.info["pid"]
        except Exception:
            pass
        return None

    def _kill(self, pid: int, name: str) -> None:
        ok, msg = su.kill_process(pid, name)
        self.plan_result.configure(text=msg, text_color=T.SUCCESS if ok else T.DANGER)
        self.refresh_processes()
