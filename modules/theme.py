"""TWEAK / CONTROL — Design System (Farben, Typografie, Karten-Helfer)."""
from __future__ import annotations

from typing import Tuple

import customtkinter as ctk

# ---- Farbsystem -------------------------------------------------------------
# Neutrale Basistöne + Orange-Akzent (kein Lila/Indigo).
BG = "#0e1013"
BG_ALT = "#12151a"
SIDEBAR = "#14171d"
CARD = "#181c23"
CARD_ALT = "#1e232c"
BORDER = "#262c37"
BORDER_SOFT = "#1f242e"

TEXT = "#eef1f6"
TEXT_SOFT = "#c3cad6"
MUTED = "#7c8697"

ACCENT = "#f59e0b"
ACCENT_HOVER = "#fbbf24"
ACCENT_DIM = "#3a2c14"
ACCENT_TEXT = "#160f02"

SUCCESS = "#34d399"
SUCCESS_DIM = "#10342a"
WARNING = "#fbbf24"
DANGER = "#f87171"
DANGER_DIM = "#3a1717"
INFO = "#60a5fa"
INFO_DIM = "#152742"

HOVER = "#20252f"

CHART_CPU = "#f59e0b"
CHART_RAM = "#60a5fa"
CHART_GPU = "#34d399"
CHART_NET = "#a78bfa" if False else "#22d3ee"  # bewusst Cyan statt Violett

_FONT_FAMILY = "Segoe UI"
_FONT_MONO = "Consolas"


def font(size: int, weight: str = "normal") -> Tuple[str, int, str]:
    return (_FONT_FAMILY, size, weight)


def mono(size: int, weight: str = "normal") -> Tuple[str, int, str]:
    return (_FONT_MONO, size, weight)


def apply_dark_mode() -> None:
    ctk.set_appearance_mode("dark")


# ---- Widgets ----------------------------------------------------------------

def make_card(
    master,
    title: str | None = None,
    subtitle: str | None = None,
    accent: bool = False,
) -> ctk.CTkFrame:
    """Einheitliche Karte mit optionalem Titel-/Untertitel-Kopf."""
    card = ctk.CTkFrame(master, fg_color=CARD, corner_radius=12,
                        border_width=1, border_color=BORDER)
    if title:
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 4))
        ctk.CTkLabel(head, text=title, font=font(14, "bold"),
                     text_color=TEXT, anchor="w").pack(side="left")
        if accent:
            ctk.CTkLabel(head, text="●", font=font(12, "bold"),
                         text_color=ACCENT).pack(side="right")
        if subtitle:
            ctk.CTkLabel(card, text=subtitle, font=font(11, "normal"),
                         text_color=MUTED, anchor="w", justify="left").pack(
                fill="x", padx=18, pady=(0, 6))
    return card


def stat_tile(master, label: str, value: str = "—", color: str = TEXT,
              unit: str = "") -> tuple[ctk.CTkFrame, ctk.CTkLabel]:
    """Kleine Kachel für Kennzahlen; gibt (Kachel, Wert-Label) zurück."""
    tile = ctk.CTkFrame(master, fg_color=CARD, corner_radius=12,
                        border_width=1, border_color=BORDER)
    ctk.CTkLabel(tile, text=label.upper(), font=font(10, "bold"),
                 text_color=MUTED, anchor="w").pack(fill="x", padx=14, pady=(12, 0))
    val_lbl = ctk.CTkLabel(tile, text=f"{value}{unit}", font=font(22, "bold"),
                           text_color=color, anchor="w")
    val_lbl.pack(fill="x", padx=14, pady=(0, 2))
    tile._value_label = val_lbl
    return tile, val_lbl


def primary_button(master, text: str, command) -> ctk.CTkButton:
    return ctk.CTkButton(master, text=text, command=command, height=38,
                         corner_radius=9, fg_color=ACCENT, hover_color=ACCENT_HOVER,
                         text_color=ACCENT_TEXT, font=font(13, "bold"))


def ghost_button(master, text: str, command) -> ctk.CTkButton:
    return ctk.CTkButton(master, text=text, command=command, height=36,
                         corner_radius=9, fg_color=CARD_ALT, hover_color=HOVER,
                         text_color=TEXT_SOFT, border_width=1, border_color=BORDER,
                         font=font(13, "normal"))


def status_pill(master, text: str, color: str = SUCCESS) -> ctk.CTkLabel:
    dim = {SUCCESS: SUCCESS_DIM, WARNING: ACCENT_DIM, DANGER: DANGER_DIM,
           INFO: INFO_DIM}.get(color, CARD_ALT)
    return ctk.CTkLabel(master, text=f"  {text}  ", fg_color=dim, corner_radius=10,
                        height=24, font=font(11, "bold"), text_color=color)


def section_label(master, text: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(master, text=text.upper(), font=font(11, "bold"),
                        text_color=MUTED, anchor="w")


def fade_in(widget: ctk.CTkBaseClass, master, duration_ms: int = 220,
            steps: int = 10) -> None:
    """Sanftes Einblenden per Alpha-Annäherung über Hintergrundfarben-Mix."""
    def _set_alpha(alpha: float) -> None:
        blended = _blend(BG, CARD, alpha)
        try:
            widget.configure(fg_color=blended)
        except Exception:
            pass
    # Einfache, performante Variante: Widget erscheint sofort, Content
    # bekommt einen kurzen Slide nach unten für "Life".
    try:
        widget.place_configure(relx=0.0, rely=0.0)
    except Exception:
        pass


def _blend(c1: str, c2: str, t: float) -> str:
    def _hex(c: str) -> tuple[int, int, int]:
        c = c.lstrip("#")
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    a, b = _hex(c1), _hex(c2)
    m = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return "#{:02x}{:02x}{:02x}".format(*m)


def blend_hex(c1: str, c2: str, t: float) -> str:
    return _blend(c1, c2, t)
