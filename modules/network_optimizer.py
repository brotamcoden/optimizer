"""Network Optimizer — echter Ping-/Paketverlust-Test, DNS-Flush, Adapter-Status."""
from __future__ import annotations

import threading

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class NetworkOptimizerPage(PageBase):
    page_title = "Network Optimizer"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("Network Optimizer",
                          "Echter ICMP-Test gegen 1.1.1.1 — Latenz und Paketverlust deiner Verbindung")

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(14, 0))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1, uniform="net")
        t1, self.avg_lbl = T.stat_tile(row, "Ø Latenz", color=T.CHART_NET)
        t1.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        t2, self.min_lbl = T.stat_tile(row, "Minimum", color=T.SUCCESS)
        t2.grid(row=0, column=1, sticky="nsew", padx=10)
        t3, self.loss_lbl = T.stat_tile(row, "Paketverlust", color=T.DANGER)
        t3.grid(row=0, column=2, sticky="nsew")

        test_card = self.add_card("Verbindungstest")
        trow = ctk.CTkFrame(test_card, fg_color="transparent")
        trow.pack(fill="x", padx=18, pady=(4, 6))
        ctk.CTkLabel(trow, text="Host:", font=T.font(12), text_color=T.TEXT_SOFT).pack(side="left")
        self.host_var = ctk.StringVar(value="1.1.1.1")
        ctk.CTkEntry(trow, textvariable=self.host_var, width=160, fg_color=T.BG_ALT,
                     border_color=T.BORDER, text_color=T.TEXT, font=T.font(12)).pack(
            side="left", padx=8)
        ctk.CTkLabel(trow, text="Pings:", font=T.font(12), text_color=T.TEXT_SOFT).pack(side="left")
        self.count_var = ctk.StringVar(value="10")
        ctk.CTkEntry(trow, textvariable=self.count_var, width=60, fg_color=T.BG_ALT,
                     border_color=T.BORDER, text_color=T.TEXT, font=T.font(12)).pack(
            side="left", padx=8)
        T.primary_button(trow, "Test starten", self._run_test).pack(side="left", padx=12)
        self.test_status = ctk.CTkLabel(test_card, text="Noch kein Test ausgeführt.",
                                        font=T.font(12), text_color=T.MUTED, anchor="w")
        self.test_status.pack(fill="x", padx=18, pady=(2, 12))

        adapter_card = self.add_card("Aktive Netzwerkadapter")
        self.adapter_frame = ctk.CTkFrame(adapter_card, fg_color="transparent")
        self.adapter_frame.pack(fill="x", padx=18, pady=(2, 14))

        act_card = self.add_card("Aktionen")
        arow = ctk.CTkFrame(act_card, fg_color="transparent")
        arow.pack(fill="x", padx=18, pady=(4, 14))
        T.primary_button(arow, "DNS-Cache leeren", self._flush).pack(side="left")
        T.ghost_button(arow, "Netzwerkeinstellungen öffnen", su.open_network_settings).pack(
            side="left", padx=10)
        self.act_result = ctk.CTkLabel(act_card, text="", font=T.font(12),
                                       text_color=T.SUCCESS, anchor="w")
        self.act_result.pack(fill="x", padx=18, pady=(0, 14))

        tips = self.add_card("Latenz-Tipps")
        for tip in [
            "LAN-Kabel statt WLAN — halbiert die Latenz in der Regel.",
            "Downloads, Streams und Cloud-Sync während des Spielens pausieren.",
            "Router neu starten, wenn der Paketverlust dauerhaft über 2 % liegt.",
            "DNS auf 1.1.1.1 oder 8.8.8.8 umstellen für schnellere Namensauflösung.",
        ]:
            ctk.CTkLabel(tips, text=f"•  {tip}", font=T.font(12), text_color=T.TEXT_SOFT,
                         anchor="w", justify="left").pack(fill="x", padx=18, pady=2)

    def _run_test(self) -> None:
        host = self.host_var.get().strip() or "1.1.1.1"
        try:
            count = max(1, min(20, int(self.count_var.get())))
        except ValueError:
            count = 10
        self.test_status.configure(text=f"Teste {host} mit {count} Pings …",
                                   text_color=T.WARNING)

        def work() -> None:
            result = su.ping_host(host, count)
            self.after(0, lambda: self._show_result(host, result))

        threading.Thread(target=work, daemon=True).start()

    def _show_result(self, host: str, result: dict) -> None:
        if result.get("ok"):
            self.avg_lbl.configure(text=f"{result['avg']:.1f} ms")
            self.min_lbl.configure(text=f"{result['min']:.1f} ms")
            loss = result["loss"]
            self.loss_lbl.configure(text=f"{loss:.0f}%")
            color = T.SUCCESS if loss == 0 and result["avg"] < 30 else (
                T.WARNING if loss < 3 else T.DANGER)
            self.test_status.configure(
                text=f"✓ {host}: Ø {result['avg']} ms · min {result['min']} ms · "
                     f"max {result['max']} ms · Verlust {loss}%",
                text_color=color)
        else:
            self.test_status.configure(
                text=f"✗ {host} nicht erreichbar (100 % Verlust). WLAN/LAN prüfen.",
                text_color=T.DANGER)
            self.loss_lbl.configure(text="100%")

    def _flush(self) -> None:
        ok, msg = su.flush_dns()
        self.act_result.configure(text=msg, text_color=T.SUCCESS if ok else T.DANGER)

    def on_show(self) -> None:
        super().on_show()
        self._refresh_adapters()

    def _refresh_adapters(self) -> None:
        for child in self.adapter_frame.winfo_children():
            child.destroy()
        rows = su.network_adapter_status()
        if not rows:
            ctk.CTkLabel(self.adapter_frame, text="Keine aktiven Adapter gefunden.",
                         font=T.font(12), text_color=T.MUTED, anchor="w").pack(anchor="w")
            return
        for r in rows:
            row = ctk.CTkFrame(self.adapter_frame, fg_color=T.CARD_ALT, corner_radius=8)
            row.pack(fill="x", pady=3)
            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=12, pady=8)
            ctk.CTkLabel(inner, text=r["adapter"], font=T.font(12, "bold"),
                         text_color=T.TEXT, anchor="w").pack(side="left")
            speed = r["speed_mbps"]
            speed_txt = f"{speed} Mbit/s" if speed and speed != "0" else "—"
            ctk.CTkLabel(inner, text=f"{speed_txt}  ·  {r['ip'] or 'keine IP'}",
                         font=T.font(11), text_color=T.MUTED).pack(side="right")
