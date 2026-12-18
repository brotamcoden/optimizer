"""RAM Optimizer — Analyse, Top-Verbraucher, Temp-Cache-Bereinigung."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class RamOptimizerPage(PageBase):
    page_title = "RAM Optimizer"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("RAM Optimizer", "Arbeitsspeicher-Analyse und sichere Bereinigung")

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(14, 0))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1, uniform="ram")
        t1, self.total_lbl = T.stat_tile(row, "Gesamt", color=T.TEXT)
        t1.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        t2, self.used_lbl = T.stat_tile(row, "Belegt", color=T.CHART_RAM)
        t2.grid(row=0, column=1, sticky="nsew", padx=10)
        t3, self.free_lbl = T.stat_tile(row, "Frei", color=T.SUCCESS)
        t3.grid(row=0, column=2, sticky="nsew")

        self.bar = ctk.CTkProgressBar(self, progress_color=T.CHART_RAM, height=10, corner_radius=6)
        self.bar.pack(fill="x", padx=28, pady=(14, 0))
        self.bar.set(0)

        card = self.add_card("Bereinigung", "Entfernt Temp-Dateien — keine Systemdateien")
        act = ctk.CTkFrame(card, fg_color="transparent")
        act.pack(fill="x", padx=18, pady=(4, 14))
        T.primary_button(act, "🧹 Temp-Dateien bereinigen", self._clean).pack(side="left")
        T.ghost_button(act, "Top-Verbraucher aktualisieren", self.refresh_processes).pack(
            side="left", padx=10)
        self.clean_result = ctk.CTkLabel(card, text="", font=T.font(12),
                                         text_color=T.SUCCESS, anchor="w")
        self.clean_result.pack(fill="x", padx=18, pady=(0, 14))

        proc_card = self.add_card("Top-Verbraucher (RAM)")
        self.proc_frame = ctk.CTkFrame(proc_card, fg_color="transparent")
        self.proc_frame.pack(fill="x", padx=18, pady=(2, 14))

        self.after(300, self._tick)

    def _tick(self) -> None:
        try:
            import psutil
            vm = psutil.virtual_memory()
            self.total_lbl.configure(text=f"{vm.total / (1024 ** 3):.1f} GB")
            self.used_lbl.configure(text=f"{vm.used / (1024 ** 3):.1f} GB")
            self.free_lbl.configure(text=f"{vm.available / (1024 ** 3):.1f} GB")
            self.bar.set(min(vm.percent / 100.0, 1.0))
        except Exception:
            pass
        self.after(1000, self._tick)

    def _clean(self) -> None:
        removed, freed = su.clean_temp_files()
        self.clean_result.configure(
            text=f"{removed} Objekte entfernt · {freed} MB freigegeben",
            text_color=T.SUCCESS if removed else T.MUTED)
        self.refresh_processes()

    def refresh_processes(self) -> None:
        for child in self.proc_frame.winfo_children():
            child.destroy()
        rows = su.top_processes(limit=10, by_cpu=False)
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
        self.clean_result.configure(text=msg, text_color=T.SUCCESS if ok else T.DANGER)
        self.refresh_processes()
