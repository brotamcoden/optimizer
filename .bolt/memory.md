# Project memory

## Product intent & audience

- Windows optimization/boost utility ("FPS Boost"-style app) for end users gaming on their own PCs.
- Features: FPS Boost (Game Mode, energy plan, background cleanup), CPU/RAM/GPU optimizer with live stats, Background Apps manager with protected process list, Startup Manager (real registry read), Windows Tweaks (reversible registry changes), ping test, backups before changes.
- Extras: kill processes from lists, temp-file cleanup with MB readout, registry backup as `.reg`, "restart as admin" button.
- Distribution/dev workflow: native Windows app built via `build.bat` producing an EXE; user tests Windows-specific actions locally.

## Brand personality & voice

- Helpful, confident, technically concrete; communication in German.
- Emphasizes transparency: features described as "real" (real registry reads, real ping tests, reversible changes, backups).

## Visual design & UX direction

- Dark, modern theme with orange accent color; unified card-based layout.
- Animated start screen: logo with pulse effect plus loading bar, rendered as an overlay over the main window, fades out when app is ready.
- Smooth page/page-change transitions; live charts for system metrics.
- Single native window is a hard UX requirement — the old WebView shell that opened a second window was removed deliberately.

## Decisions, constraints & rationale

- Replaced the WebView-based shell with a single native window to fix the "two windows" bug.
- Start animation driven by a C animation engine under `native_c/` (`tc_anim.c` + build script), compiled with Visual Studio into a DLL targeting ~120 FPS; automatic Python fallback when the DLL is absent so the app still works.
- Safety constraints: protected processes (System, Defender, anti-cheat, Steam/Fortnite) can never be killed; all Windows Tweaks are reversible; backups (including `.reg` export) are made before changes.
- App can require admin rights (has a "restart as admin" action).
- Build relies on `build.bat`; no password/token storage involved.

## Open questions & assumptions

- Windows-specific behavior (Game Mode, ping test, registry tweaks) untested in dev environment — user must verify locally after running `build.bat`.
- Assumed user has Visual Studio available for the optional C DLL build; fallback covers absence.
- Exact target Windows versions not yet confirmed.