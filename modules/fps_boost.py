"""FPS Boost — Game Mode, Energieplan, Hintergrund-Check mit Log."""
from __future__ import annotations

import customtkinter as ctk

from modules import theme as T
from modules import system_utils as su
from modules.page_base import PageBase


class FpsBoostPage(PageBase):
    page_title = "FPS Boost"

    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.build_header("FPS Boost",
                          "Ein-Klick-Profil: Game Mode, Höchstleistung, Hintergrund aufräumen")

        status = self.add_card("Status", "Was dieses Profil macht — jede Aktion wird geloggt")
        self.status_pill_host = ctk.CTkFrame(status, fg_color="transparent")
        self.status_pill_host.pack(fill="x", padx=18, pady=(4, 10))

        actions = ctk.CTkFrame(status, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(4, 16))
        T.primary_button(actions, "⚡ FPS-Boost jetzt anwenden", self._run_boost).pack(side="left")
        T.ghost_button(actions, "Zurücksetzen (Windows-Optik)", self._restore).pack(
            side="left", padx=10)

        self.log = self.add_log(height=180)
        self.log_msg(self.log, "Bereit. Klicke auf 'FPS-Boost jetzt anwenden'.")

    # ------------------------------------------------------------------
    def _run_boost(self) -> None:
        def work() -> None:
            results = []
            ok, msg = su.apply_game_mode(True)
            results.append(("Game Mode", ok, msg))
            ok2, msg2 = su.set_power_scheme("high")
            results.append(("Energieplan", ok2, msg2))
            ok3, msg3 = su.apply_network_throttling_off()
            results.append(("Netz-Drossel", ok3, msg3))
            ok4, msg4 = su.apply_game_priority_boost()
            results.append(("Game-Priorität", ok4, msg4))
            killed, kmsgs = su.cleanup_background_processes()
            self.after(0, lambda: self._finish_boost(results, killed, kmsgs))

        self.log_msg(self.log, "Starte FPS-Boost …")
        import threading
        threading.Thread(target=work, daemon=True).start()

    def _finish_boost(self, results, killed, kmsgs) -> None:
        for child in self.status_pill_host.winfo_children():
            child.destroy()
        all_ok = all(ok for _, ok, _ in results)
        T.status_pill(self.status_pill_host,
                      "FPS-Boost aktiv" if all_ok else "Teilweise aktiv",
                      T.SUCCESS if all_ok else T.WARNING).pack(side="left")
        for name, ok, msg in results:
            self.log_msg(self.log, f"{name}: {msg}")
        if killed:
            self.log_msg(self.log, f"{killed} Hintergrund-Apps beendet: {', '.join(kmsgs[:5])}")
        elif not kmsgs:
            self.log_msg(self.log, "Keine unnötigen Hintergrund-Apps gefunden — System bereits sauber.")

    def _restore(self) -> None:
        ok, msg = su.restore_visual_defaults()
        su.apply_game_mode(False)
        su.set_power_scheme("balanced")
        self.log_msg(self.log, msg + " Game Mode aus, Energieplan 'Ausbalanciert'.")
