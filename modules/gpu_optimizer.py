"""GPU Optimizer — Erkennung von NVIDIA / AMD / Intel, Treiber & VRAM."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class GpuOptimizerPage(PageBase):
    page_title = "GPU Optimizer"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        gpu = su.gpu_name()
        self.build_header("GPU Optimizer", gpu)

        card = self.add_card("Grafikkarte")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=(2, 14))
        self.gpu_name_lbl = ctk.CTkLabel(inner, text=gpu, font=T.font(14, "bold"),
                                         text_color=T.TEXT, anchor="w")
        self.gpu_name_lbl.pack(anchor="w")
        self.gpu_detail = ctk.CTkLabel(inner, text="Erkennung läuft …",
                                       font=T.font(12), text_color=T.MUTED, anchor="w")
        self.gpu_detail.pack(anchor="w", pady=(4, 0))

        sched = self.add_card("Hardware-GPU-Planung (HAGS)",
                              "Kann Frametimes verbessern — erfordert Admin & Neustart")
        srow = ctk.CTkFrame(sched, fg_color="transparent")
        srow.pack(fill="x", padx=18, pady=(4, 14))
        T.primary_button(srow, "HAGS aktivieren", lambda: self._hags(True)).pack(side="left")
        T.ghost_button(srow, "HAGS deaktivieren", lambda: self._hags(False)).pack(
            side="left", padx=10)
        self.sched_result = ctk.CTkLabel(sched, text="", font=T.font(12),
                                         text_color=T.TEXT_SOFT, anchor="w")
        self.sched_result.pack(fill="x", padx=18, pady=(0, 14))

        tips = self.add_card("Empfehlungen")
        for tip in [
            "Treiber aktuell halten: NVIDIA GeForce Experience / AMD Adrenalin / Intel DSA.",
            "Im NVIDIA Control Panel 'Niedrige Latenz: Ultra' für Spiele setzen.",
            "Monitor per DisplayPort anschließen und die höchste vom Monitor unterstützte Hz-Zahl wählen.",
            "Windows: Einstellungen → Display → Grafik → Spiele standardmäßig mit GPU beschleunigen.",
        ]:
            ctk.CTkLabel(tips, text=f"•  {tip}", font=T.font(12), text_color=T.TEXT_SOFT,
                         anchor="w", justify="left").pack(fill="x", padx=18, pady=2)

    def _detect(self) -> None:
        try:
            import subprocess as sp
            out = sp.check_output(
                ["wmic", "path", "win32_VideoController", "get", "name,AdapterRAM,DriverVersion"],
                creationflags=sp.CREATE_NO_WINDOW, text=True, timeout=8)
            lines = [l.strip() for l in out.splitlines() if l.strip()]
            self.gpu_detail.configure(text="\n".join(lines[1:]) or "Keine Details verfügbar.")
        except Exception:
            self.gpu_detail.configure(text="Detailabfrage nicht verfügbar.")

    def _hags(self, enable: bool) -> None:
        ok, msg = su.apply_hardware_accelerated_gpu_scheduling(enable)
        self.sched_result.configure(text=msg, text_color=T.SUCCESS if ok else T.WARNING)

    def on_show(self) -> None:
        super().on_show()
        self._detect()
