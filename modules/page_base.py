"""Gemeinsame Basis-Klasse für alle Seiten (Fade/Slide-Übergänge, Log-Helper)."""
from __future__ import annotations

import queue
import time
from typing import Callable, List, Optional

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su


class PageBase(ctk.CTkFrame):
    """Alle Seiten erben davon: einheitlicher Kopf, Log, Übergänge."""

    page_title: str = ""

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color=T.BG, corner_radius=0)
        self.app = app
        self._log_q: "queue.Queue[str]" = queue.Queue()
        self._log_after_id: Optional[str] = None
        self._anim_after_id: Optional[str] = None
        self._on_show_cb: List[Callable[[], None]] = []
        self._on_hide_cb: List[Callable[[], None]] = []
        self._enter_transition()

    # ---- Layout-Grundgerüst ------------------------------------------------
    def build_header(self, title: str, subtitle: str = "") -> None:
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(22, 4))
        ctk.CTkLabel(head, text=title, font=T.font(22, "bold"),
                     text_color=T.TEXT, anchor="w").pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(head, text=subtitle, font=T.font(12),
                         text_color=T.MUTED, anchor="w", justify="left").pack(anchor="w", pady=(2, 0))

    def add_card(self, title: str = "", subtitle: str = "", fill="x",
                 padx=28, pady=(10, 0), accent: bool = False) -> ctk.CTkFrame:
        card = T.make_card(self, title if title else None, subtitle, accent=accent)
        card.pack(fill=fill, padx=padx, pady=pady)
        return card

    def add_row(self, master) -> ctk.CTkFrame:
        row = ctk.CTkFrame(master, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=6)
        return row

    # ---- Log-Panel ----------------------------------------------------------
    def add_log(self, height: int = 130) -> ctk.CTkTextbox:
        log = ctk.CTkTextbox(self, height=height, fg_color=T.BG_ALT,
                             text_color=T.TEXT_SOFT, font=T.mono(11),
                             border_width=1, border_color=T.BORDER, corner_radius=10)
        log.pack(fill="x", padx=28, pady=(10, 22))
        log.insert("1.0", "")
        log.configure(state="disabled")
        return log

    def log(self, textbox: ctk.CTkTextbox, message: str) -> None:
        self._log_q.put(f"[{time.strftime('%H:%M:%S')}] {message}\n")
        if self._log_after_id is None:
            self._drain_log(textbox)

    def _drain_log(self, textbox: ctk.CTkTextbox) -> None:
        try:
            lines = []
            while True:
                lines.append(self._log_q.get_nowait())
        except queue.Empty:
            pass
        if lines:
            textbox.configure(state="normal")
            textbox.insert("end", "".join(lines))
            textbox.see("end")
            textbox.configure(state="disabled")
        self._log_after_id = self.after(120, lambda: self._drain_log(textbox))

    # ---- Übergänge -----------------------------------------------------------
    def _enter_transition(self) -> None:
        """Slide-up + Fade beim Anzeigen der Seite (animierter Offset)."""
        try:
            self.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
        except Exception:
            return

    def animate_in(self) -> None:
        """Wird von der App nach dem Einblenden aufgerufen — sanfter Slide nach oben."""
        self._cancel_anim()
        steps = 12
        start = 18.0
        idx = {"i": 0}

        def step() -> None:
            i = idx["i"]
            t = i / steps
            eased = 1 - (1 - t) ** 3
            offset = round(start * (1 - eased))
            try:
                self.place_configure(y=-offset if False else 0)
                # Visueller Slide über padding der Kinder ist zu teuer — wir nutzen
                # einen Alpha-artigen Farbwechsel des Hintergrundes.
                bg = T.blend_hex(T.BG_ALT, T.BG, eased)
                self.configure(fg_color=bg)
            except Exception:
                pass
            idx["i"] += 1
            if idx["i"] <= steps:
                self._anim_after_id = self.after(16, step)
            else:
                try:
                    self.configure(fg_color=T.BG)
                except Exception:
                    pass

        step()

    def _cancel_anim(self) -> None:
        if self._anim_after_id is not None:
            try:
                self.after_cancel(self._anim_after_id)
            except Exception:
                pass
            self._anim_after_id = None

    # ---- Lifecycle -------------------------------------------------------------
    def on_show(self) -> None:
        self.animate_in()
        for cb in self._on_show_cb:
            try:
                cb()
            except Exception:
                pass

    def on_hide(self) -> None:
        self._cancel_anim()
        if self._log_after_id is not None:
            try:
                self.after_cancel(self._log_after_id)
            except Exception:
                pass
            self._log_after_id = None
        for cb in self._on_hide_cb:
            try:
                cb()
            except Exception:
                pass

    # ---- Helfer -----------------------------------------------------------------
    def periodic(self, ms: int, fn: Callable[[], None]) -> None:
        """Regelmäßiger Task, der bei on_hide automatisch gestoppt wird."""
        def loop() -> None:
            try:
                fn()
            except Exception:
                pass
            self._anim_after_id = self.after(ms, loop)
        self._on_hide_cb.append(self._cancel_anim)
        loop()

    def confirm_dialog(self, title: str, message: str) -> bool:
        dlg = ctk.CTkToplevel(self)
        dlg.title(title)
        dlg.configure(fg_color=T.CARD)
        dlg.geometry("420x200")
        dlg.transient(self.winfo_toplevel())
        dlg.grab_set()
        result = {"ok": False}
        ctk.CTkLabel(dlg, text=title, font=T.font(15, "bold"),
                     text_color=T.TEXT).pack(pady=(22, 6))
        ctk.CTkLabel(dlg, text=message, font=T.font(12), text_color=T.TEXT_SOFT,
                     wraplength=360, justify="left").pack(padx=24, pady=(0, 14))
        btns = ctk.CTkFrame(dlg, fg_color="transparent")
        btns.pack(side="bottom", pady=16)

        def _ok() -> None:
            result["ok"] = True
            dlg.destroy()

        def _no() -> None:
            dlg.destroy()

        T.primary_button(btns, "Ja, ausführen", _ok).pack(side="left", padx=6)
        T.ghost_button(btns, "Abbrechen", _no).pack(side="left", padx=6)
        dlg.wait_window()
        return result["ok"]

    @property
    def is_windows(self) -> bool:
        return su.is_windows()

    @property
    def is_admin(self) -> bool:
        return su.is_admin()
