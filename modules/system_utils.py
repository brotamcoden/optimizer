"""TWEAK / CONTROL — System-Utilities (Windows-only Aktionen, plattformneutral testbar)."""
from __future__ import annotations

import ctypes
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from typing import Dict, List, Optional, Tuple

APP_VERSION = "2.0.0"

# Prozesse, die niemals beendet werden dürfen (System, Sicherheit, Anti-Cheat).
PROTECTED_PROCESSES = {
    "system", "registry", "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe",
    "services.exe", "lsass.exe", "svchost.exe", "dwm.exe", "explorer.exe",
    "fontdrvhost.exe", "sihost.exe", "taskhostw.exe", "ctfmon.exe", "conhost.exe",
    "spoolsv.exe", "msmpeng.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
    "wdwatchdog.exe", "wdfilter.exe", "wdnisdrv.exe", "memory compression",
    "audiodg.exe", "audioendpointbuilder.exe", "audiosrv.exe", "searchindexer.exe",
    "phonecoreservice.exe", "wudfhost.exe", "dllhost.exe", "runtimebroker.exe",
    "applicationframehost.exe", "startmenuexperiencehost.exe", "shellexperiencehost.exe",
    "textinputhost.exe", "searchapp.exe", "widgets.exe", "gamebar.exe",
    "taskmgr.exe", "cmd.exe", "powershell.exe", "windowsterminal.exe",
    "vgtray.exe", "vgk.sys", "beservice.exe", "easyanticheat.exe", "eac.exe",
    "rigellauncher.exe", "e04e9c8d_a7c0_4f36_b3c9_e34e5e2f8c11.exe",
    "steam.exe", "steamservice.exe", "steamwebhelper.exe", "epicgameslauncher.exe",
    "fortniteclient-win64-shipping.exe", "epicwebhelper.exe",
}


def is_windows() -> bool:
    return platform.system() == "Windows"


def is_admin() -> bool:
    if not is_windows():
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())  # type: ignore[attr-defined]
    except Exception:
        return False


def get_backups_dir() -> str:
    base = os.environ.get("APPDATA") if is_windows() else tempfile.gettempdir()
    if not base:
        base = os.path.expanduser("~")
    path = os.path.join(base, "TWEAK_CONTROL", "backups")
    os.makedirs(path, exist_ok=True)
    return path


def timestamped_name(prefix: str, ext: str = "") -> str:
    stamp = time.strftime("%Y-%m-%d_%H%M%S")
    return f"{prefix}_{stamp}{ext}"


def backup_file(src: str) -> Optional[str]:
    if not os.path.isfile(src):
        return None
    dst = os.path.join(get_backups_dir(), timestamped_name(os.path.basename(src)))
    shutil.copy2(src, dst)
    return dst


# ---- Systeminformationen ------------------------------------------------------

def cpu_info() -> Dict[str, object]:
    info: Dict[str, object] = {
        "name": platform.processor() or "Unbekannte CPU",
        "cores": os.cpu_count() or 0,
        "arch": platform.machine(),
    }
    try:
        import psutil
        info["cores"] = psutil.cpu_count(logical=True) or 0
        info["physical_cores"] = psutil.cpu_count(logical=False) or 0
        freq = psutil.cpu_freq()
        if freq:
            info["freq_ghz"] = round(freq.current / 1000.0, 2)
    except Exception:
        pass
    return info


def ram_info() -> Dict[str, object]:
    try:
        import psutil
        vm = psutil.virtual_memory()
        return {
            "total_gb": round(vm.total / (1024 ** 3), 1),
            "used_gb": round(vm.used / (1024 ** 3), 1),
            "percent": vm.percent,
        }
    except Exception:
        return {"total_gb": 0, "used_gb": 0, "percent": 0}


def gpu_name() -> str:
    if not is_windows():
        return "Nicht verfügbar (kein Windows)"
    try:
        import subprocess as sp
        out = sp.check_output(
            ["wmic", "path", "win32_VideoController", "get", "name"],
            creationflags=getattr(sp, "CREATE_NO_WINDOW", 0), text=True, timeout=8)
        lines = [l.strip() for l in out.splitlines() if l.strip() and l.strip() != "Name"]
        return " | ".join(lines) if lines else "Unbekannte GPU"
    except Exception:
        return "Unbekannte GPU"


def windows_edition() -> str:
    return f"{platform.system()} {platform.release()} ({platform.version()})"


# ---- Energiepläne -------------------------------------------------------------

POWER_SCHEMES = {
    "ultimate": "e9a42b02-d5df-448d-aa00-03f14749eb61",
    "high": "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
    "balanced": "381b4222-f694-41f0-9685-ff5bb260df2e",
}


def set_power_scheme(key: str) -> Tuple[bool, str]:
    guid = POWER_SCHEMES.get(key)
    if not guid:
        return False, "Unbekannter Energieplan."
    if not is_windows():
        return False, "Nur unter Windows verfügbar."
    try:
        subprocess.run(["powercfg", "/setactive", guid],
                       creationflags=subprocess.CREATE_NO_WINDOW, timeout=10)
        return True, f"Energieplan aktiv: {key}"
    except Exception as exc:
        return False, f"Fehler: {exc}"


def active_power_scheme() -> str:
    if not is_windows():
        return "Balanced"
    try:
        out = subprocess.check_output(["powercfg", "/getactivescheme"],
                                      creationflags=subprocess.CREATE_NO_WINDOW,
                                      text=True, timeout=10)
        if "Ultimate" in out:
            return "Ultimate Performance"
        if "High" in out:
            return "Höchstleistung"
        if "Balanced" in out or "Ausbalanciert" in out:
            return "Ausbalanciert"
        return out.strip().splitlines()[-1] if out.strip() else "Unbekannt"
    except Exception:
        return "Unbekannt"


# ---- Prozesse & Cleanup -------------------------------------------------------

def top_processes(limit: int = 8, by_cpu: bool = True) -> List[Tuple[str, float, float]]:
    """Gibt (Name, CPU %, RAM MB) der Top-Prozesse zurück."""
    try:
        import psutil
        procs = []
        for p in psutil.process_iter(["name", "cpu_percent", "memory_info"]):
            try:
                info = p.info
                mem = info.get("memory_info")
                mem_mb = (mem.rss / (1024 * 1024)) if mem else 0.0
                procs.append((info.get("name") or "?",
                              float(info.get("cpu_percent") or 0.0), mem_mb))
            except Exception:
                continue
        key = (lambda x: x[1]) if by_cpu else (lambda x: x[2])
        procs.sort(key=key, reverse=True)
        return procs[:limit]
    except Exception:
        return []


def kill_process(pid: int, name: str = "") -> Tuple[bool, str]:
    lname = (name or "").lower()
    if lname in PROTECTED_PROCESSES:
        return False, f"'{name}' ist geschützt (System/Spiel/Anti-Cheat)."
    try:
        import psutil
        p = psutil.Process(pid)
        pname = (p.name() or "").lower()
        if pname in PROTECTED_PROCESSES:
            return False, f"'{p.name()}' ist geschützt."
        p.terminate()
        try:
            p.wait(timeout=3)
        except Exception:
            if not is_admin():
                return False, f"'{p.name()}' benötigt Admin-Rechte."
            p.kill()
        return True, f"'{p.name()}' beendet."
    except psutil.NoSuchProcess:  # type: ignore[union-attr]
        return False, "Prozess existiert nicht mehr."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def safe_cleanup_targets() -> List[Dict[str, str]]:
    """Prozesse, die für Gaming sicher beendet werden können."""
    safe = [
        "onedrive.exe", "teams.exe", "ms-teams.exe", "slack.exe", "discordtokendeck.exe",
        "spotify.exe", "itunes.exe", "skype.exe", "zoom.exe", "webexmta.exe",
        "yourphone.exe", "phoneexperiencehost.exe", "copilot.exe", "msedgewebview2.exe",
        "bingwallpaper.exe", "dlafolder.exe", "onedriveupdater.exe", "adobearm.exe",
        "acrotray.exe", "googlecrashhandler.exe", "googlecrashhandler64.exe",
        "opera.exe", "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe",
    ]
    return [{"name": n} for n in safe]


def cleanup_background_processes(extra_names: Optional[List[str]] = None) -> Tuple[int, List[str]]:
    """Beendet bekannte, nicht benötigte Hintergrund-Apps. Gibt (Anzahl, Meldungen)."""
    targets = {d["name"] for d in safe_cleanup_targets()}
    if extra_names:
        for n in extra_names:
            ln = n.lower()
            if ln not in PROTECTED_PROCESSES:
                targets.add(ln)
    killed, messages = 0, []
    try:
        import psutil
    except Exception:
        return 0, ["psutil nicht verfügbar."]
    for p in psutil.process_iter(["pid", "name"]):
        try:
            name = (p.info.get("name") or "").lower()
            if name in targets and name not in PROTECTED_PROCESSES:
                p.terminate()
                try:
                    p.wait(timeout=3)
                    killed += 1
                    messages.append(f"{name} beendet")
                except Exception:
                    messages.append(f"{name} konnte nicht beendet werden (Admin nötig)")
        except Exception:
            continue
    return killed, messages


def clean_temp_files() -> Tuple[int, int]:
    """Löscht Dateien in %TEMP%; gibt (Dateien, freigegebene MB)."""
    removed, freed = 0, 0
    paths = [tempfile.gettempdir()]
    if is_windows():
        paths.append(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Temp"))
    for base in paths:
        if not os.path.isdir(base):
            continue
        for entry in os.scandir(base):
            try:
                if entry.is_file(follow_symlinks=False):
                    size = entry.stat().st_size
                    os.remove(entry.path)
                    removed += 1
                    freed += size
                elif entry.is_dir(follow_symlinks=False):
                    shutil.rmtree(entry.path, ignore_errors=True)
                    removed += 1
            except Exception:
                continue
    return removed, freed // (1024 * 1024)


def purge_standing_pagefile_hint() -> str:
    return "Standby-Speicher wird beim nächsten Neustart vollständig freigegeben."


# ---- Netzwerk -------------------------------------------------------------------

def ping_host(host: str = "1.1.1.1", count: int = 4, timeout: float = 1.0) -> Dict[str, object]:
    """Echter ICMP-Ping über System-Ping. Gibt min/avg/max ms und Verlust % zurück."""
    latencies: List[float] = []
    lost = 0
    if is_windows():
        cmd = ["ping", "-n", str(count), "-w", str(int(timeout * 1000)), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(int(timeout)), host]
    try:
        out = subprocess.check_output(cmd, text=True, timeout=count * timeout + 8)
        for line in out.splitlines():
            line = line.lower()
            if "zeitüberschreitung" in line or "timed out" in line or "unreachable" in line:
                lost += 1
            elif "zeit=" in line or "time=" in line or "time<" in line:
                try:
                    seg = line.split("time=", 1)[1] if "time=" in line else line.split("zeit=", 1)[1]
                    if "time<" in line:
                        seg = "1"
                    val = float(seg.split()[0].replace(",", "."))
                    latencies.append(val)
                except Exception:
                    pass
    except subprocess.CalledProcessError:
        lost = count
    except Exception:
        return {"ok": False, "min": 0, "avg": 0, "max": 0, "loss": 100.0, "count": count}
    if len(latencies) + lost < count:
        lost = count - len(latencies)
    if latencies:
        return {"ok": True, "min": min(latencies), "avg": round(sum(latencies) / len(latencies), 1),
                "max": max(latencies), "loss": round(100.0 * lost / max(1, count), 1),
                "count": count}
    return {"ok": False, "min": 0, "avg": 0, "max": 0, "loss": 100.0, "count": count}


def flush_dns() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows verfügbar."
    try:
        subprocess.run(["ipconfig", "/flushdns"], creationflags=subprocess.CREATE_NO_WINDOW,
                       timeout=10, check=True)
        return True, "DNS-Cache geleert."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def network_adapter_status() -> List[Dict[str, str]]:
    try:
        import psutil
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()
        rows = []
        for name, st in stats.items():
            if not st.isup:
                continue
            ip = ""
            for a in addrs.get(name, []):
                if str(getattr(a, "family", "")) .endswith("AF_INET"):
                    ip = a.address
                    break
            rows.append({"adapter": name, "speed_mbps": str(st.speed), "ip": ip})
        return rows
    except Exception:
        return []


# ---- Autostart (Registry + Startup-Ordner) ---------------------------------------

def list_startup_entries() -> List[Dict[str, str]]:
    entries: List[Dict[str, str]] = []
    if is_windows():
        import winreg  # type: ignore
        hives = [
            (winreg.HKEY_CURRENT_USER, "HKCU"),
            (winreg.HKEY_LOCAL_MACHINE, "HKLM"),
        ]
        for hive, tag in hives:
            try:
                key = winreg.OpenKey(hive,
                                     r"Software\Microsoft\Windows\CurrentVersion\Run")
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        entries.append({"name": name, "command": str(value), "source": tag})
                        i += 1
                    except OSError:
                        break
            except OSError:
                continue
        startup_folder = os.path.join(
            os.environ.get("APPDATA", ""),
            r"Microsoft\Windows\Start Menu\Programs\Startup")
        if os.path.isdir(startup_folder):
            for f in os.listdir(startup_folder):
                entries.append({"name": f, "command": startup_folder, "source": "Ordner"})
    else:
        entries.append({"name": "Hinweis", "command": "Autostart nur unter Windows auslesbar",
                        "source": "Info"})
    return entries


def disable_startup_entry(hkcu: bool, name: str) -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    import winreg  # type: ignore
    hive = winreg.HKEY_CURRENT_USER if hkcu else winreg.HKEY_LOCAL_MACHINE
    try:
        key = winreg.OpenKey(hive, r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                             winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, name)
        winreg.CloseKey(key)
        return True, f"Autostart-Eintrag '{name}' deaktiviert."
    except OSError as exc:
        return False, f"Konnte '{name}' nicht entfernen: {exc}"


# ---- Fortnite GameUserSettings (Potato Graphics) -----------------------------------

def fortnite_config_path() -> Optional[str]:
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                        "FortniteGame", "Saved", "Config", "WindowsClient",
                        "GameUserSettings.ini")
    return base if os.path.isfile(base) else None


def apply_potato_graphics(resolution: str = "1280x720", fps_cap: int = 60) -> Tuple[bool, str]:
    path = fortnite_config_path()
    if not path:
        return False, ("GameUserSettings.ini nicht gefunden. "
                       "Fortnite wurde mindestens einmal gestartet?")
    backup = backup_file(path)
    if not backup:
        return False, "Backup fehlgeschlagen — Änderung abgebrochen."
    w, h = resolution.split("x")
    lines = [
        "[/Script/FortniteGame.FortniteGameUserSettings]",
        f"ResolutionSizeX={w}",
        f"ResolutionSizeY={h}",
        f"LastUserConfirmedResolutionSizeX={w}",
        f"LastUserConfirmedResolutionSizeY={h}",
        "PreferredFullscreenMode=1",
        "FullscreenMode=1",
        f"FrameRateLimit={fps_cap}.000000",
        "bUseDynamicResolution=0",
        "bUseGPUCurb=0",
        "",
        "[SystemSettings]",
        "r.ScreenPercentage=75",
        "r.ShadowQuality=0",
        "r.SSR.Quality=0",
        "r.BloomQuality=0",
        "r.EyeAdaptationQuality=0",
        "r.AmbientOcclusionLevels=0",
        "r.PostProcessAAQuality=0",
        "sg.ResolutionQuality=50.000000",
        "sg.ViewDistanceQuality=0",
        "sg.AntiAliasingQuality=0",
        "sg.ShadowQuality=0",
        "sg.PostProcessQuality=0",
        "sg.TextureQuality=0",
        "sg.EffectsQuality=0",
        "sg.FoliageQuality=0",
    ]
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return True, f"Potato-Grafik aktiv ({resolution}, {fps_cap} FPS-Limit). Backup: {os.path.basename(backup)}"
    except Exception as exc:
        return False, f"Schreibfehler: {exc}"


# ---- Windows-Tweaks (Registry, umkehrbar) ------------------------------------------

def apply_game_mode(enabled: bool) -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    try:
        import winreg  # type: ignore
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\GameBar")
        winreg.SetValueEx(key, "AllowAutoGameMode", 0, winreg.REG_DWORD, 1 if enabled else 0)
        winreg.SetValueEx(key, "AutoGameModeEnabled", 0, winreg.REG_DWORD, 1 if enabled else 0)
        winreg.CloseKey(key)
        return True, f"Game Mode {'aktiviert' if enabled else 'deaktiviert'}."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_hardware_accelerated_gpu_scheduling(enabled: bool) -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    if not is_admin():
        return False, "Administratorrechte erforderlich (HKLM)."
    try:
        import winreg  # type: ignore
        key = winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE,
                               r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers")
        winreg.SetValueEx(key, "HwSchMode", 0, winreg.REG_DWORD, 2 if enabled else 1)
        winreg.CloseKey(key)
        return True, f"HAGS {'aktiviert' if enabled else 'deaktiviert'} (Neustart empfohlen)."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_visual_effects_performance() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    try:
        subprocess.run(
            ["reg", "add", r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
             "/v", "VisualFXSetting", "/t", "REG_DWORD", "/d", "2", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
             "/v", "TaskbarAnimations", "/t", "REG_DWORD", "/d", "0", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKCU\Control Panel\Desktop",
             "/v", "UserPreferencesMask", "/t", "REG_BINARY", "/d", "9012038010000000", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        return True, "Visuelle Effekte auf Performance gestellt."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_disable_transparency() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    try:
        import winreg  # type: ignore
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                               r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        winreg.SetValueEx(key, "EnableTransparency", 0, winreg.REG_DWORD, 0)
        winreg.CloseKey(key)
        return True, "Transparenz deaktiviert."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_network_latency_tweaks() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    if not is_admin():
        return False, "Administratorrechte erforderlich."
    try:
        subprocess.run(
            ["reg", "add", r"HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
             "/v", "TcpAckFrequency", "/t", "REG_DWORD", "/d", "1", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
             "/v", "TCPNoDelay", "/t", "REG_DWORD", "/d", "1", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKLM\SOFTWARE\Microsoft\MSMQ\Parameters",
             "/v", "TCPNoDelay", "/t", "REG_DWORD", "/d", "1", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        return True, "TCP-Latenz-Tweaks gesetzt (Neustart empfohlen)."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_network_throttling_off() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    if not is_admin():
        return False, "Administratorrechte erforderlich."
    try:
        subprocess.run(
            ["reg", "add", r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
             "/v", "NetworkThrottlingIndex", "/t", "REG_DWORD", "/d", "4294967295", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
             "/v", "SystemResponsiveness", "/t", "REG_DWORD", "/d", "0", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        return True, "Netzwerk-Drosselung aus, Systemreaktivität maximiert."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def apply_game_priority_boost() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    if not is_admin():
        return False, "Administratorrechte erforderlich."
    try:
        base = r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games"
        subprocess.run(["reg", "add", base, "/v", "GPU Priority", "/t", "REG_DWORD", "/d", "8", "/f"],
                       creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(["reg", "add", base, "/v", "Priority", "/t", "REG_DWORD", "/d", "6", "/f"],
                       creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(["reg", "add", base, "/v", "Scheduling Category", "/t", "REG_SZ", "/d", "High", "/f"],
                       creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(["reg", "add", base, "/v", "SFIO Priority", "/t", "REG_DWORD", "/d", "6", "/f"],
                       creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        return True, "Spiel-Priorität erhöht."
    except Exception as exc:
        return False, f"Fehler: {exc}"


def restore_visual_defaults() -> Tuple[bool, str]:
    if not is_windows():
        return False, "Nur unter Windows."
    try:
        subprocess.run(
            ["reg", "add", r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
             "/v", "VisualFXSetting", "/t", "REG_DWORD", "/d", "0", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        subprocess.run(
            ["reg", "add", r"HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
             "/v", "EnableTransparency", "/t", "REG_DWORD", "/d", "1", "/f"],
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
        return True, "Windows-Optik auf Standard zurückgesetzt."
    except Exception as exc:
        return False, f"Fehler: {exc}"


# ---- Backup / Restore -----------------------------------------------------------------

def backup_registry_tweaks() -> Optional[str]:
    if not is_windows():
        return None
    dst = os.path.join(get_backups_dir(), timestamped_name("registry_tweaks", ".reg"))
    keys = [
        r"HKCU\Software\Microsoft\GameBar",
        r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
        r"HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
        r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
    ]
    ok_any = False
    with open(dst, "w", encoding="utf-16-le") as f:
        f.write("\ufeffWindows Registry Editor Version 5.00\n\n")
        for k in keys:
            try:
                out = subprocess.check_output(["reg", "export", k, "nul"], text=True)
            except Exception:
                pass
            try:
                tmp = dst + f".{abs(hash(k))}.tmp"
                subprocess.run(["reg", "export", k, tmp, "/y"],
                               creationflags=subprocess.CREATE_NO_WINDOW, timeout=10, check=True)
                with open(tmp, "r", encoding="utf-16-le") as t:
                    f.write(t.read() + "\n")
                os.remove(tmp)
                ok_any = True
            except Exception:
                continue
    return dst if ok_any else None


def open_task_manager() -> None:
    if is_windows():
        subprocess.Popen(["taskmgr"], creationflags=subprocess.CREATE_NO_WINDOW)


def open_resource_monitor() -> None:
    if is_windows():
        subprocess.Popen(["perfmon", "/res"], creationflags=subprocess.CREATE_NO_WINDOW)


def open_network_settings() -> None:
    if is_windows():
        subprocess.Popen(["ms-settings:network"], shell=False)


def elevate_self() -> None:
    """Startet die App als Administrator neu (Windows)."""
    if not is_windows():
        return
    try:
        ctypes.windll.shell32.ShellExecuteW(  # type: ignore[attr-defined]
            None, "runas", sys.executable, " ".join(f'"{a}"' for a in sys.argv), None, 1)
    except Exception:
        pass
    os._exit(0)
