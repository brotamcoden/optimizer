================================================================================
  OVERRIDE — TWEAK / CONTROL
================================================================================

1. UEBERBLICK
-------------
TWEAK / CONTROL ist eine professionelle Windows-Desktop-Anwendung zur sicheren
Systemanalyse, Gaming-Vorbereitung und Konfigurationsverwaltung.

Enthaltene Bereiche:
  - Dashboard          : Live CPU, RAM, Prozesse, Systemreserve, GPU,
                         Windows-Version und Energieplan
  - FPS Boost          : Game Mode, Energieplan, Grafik- & Autostart-Check mit Log
  - Potato Graphics    : Sichere Fortnite GameUserSettings.ini-Optimierung (720p,
                         900p, 60 FPS Limit, niedrige Effekte/Schatten) mit
                         automatischem Backup vor jeder Aenderung
  - CPU Optimizer      : CPU-Modell, Kerne/Threads, Live-Auslastung, Top-Prozesse,
                         Task-Manager-Verknuepfung & sichere Energieprofil-Auswahl
  - RAM Optimizer      : RAM-Analyse, Top-Verbraucher, Temp-Cache-Pruefung
  - GPU Optimizer      : Erkennt NVIDIA, AMD und integrierte Intel-Grafik (UHD,
                         Iris Xe, Arc) inkl. Treiberversion & VRAM
  - Background Apps    : Ressourcen-Manager mit Schutz fuer Windows-Systemprozesse,
                         Sicherheitssoftware, Treiber & Anti-Cheat
  - Startup Manager    : Echte Autostart-Analyse (Registry & Startup-Ordner)
  - Windows Tweaks     : Erklaerte, umkehrbare Windows-Gaming-Einstellungen
  - Network Optimizer  : Echter ICMP-Ping- & Paketverlust-Test (z.B. 1.1.1.1),
                         Adapter-Status, DNS-Flush & Windows-Netzwerk-Links
  - Backup & Restore   : Vollstaendige Sicherung & Wiederherstellung von
                         System-Tweaks und Fortnite GameUserSettings.ini
  - Settings           : Theme, Version, Systeminfos, Backup-Pfad & Autostart

2. SYSTEMVORAUSSETZUNGEN
------------------------
- Windows 10 oder Windows 11 (64-Bit empfohlen)
- Fuer direkten Start per Python: Python 3.10 oder neuer (mit "Add to PATH")
- Fuer die fertige EXE (nach build.bat): Kein Python auf dem Ziel-PC noetig!
- Microsoft Edge WebView2 Runtime wird NICHT mehr benoetigt: die App ist jetzt
  komplett in einem einzigen nativen Fenster (CustomTkinter) mit eingebauter
  Splash-Animation beim Start. Es oeffnet sich kein zweites Fenster mehr.
- Die App startet ohne Administratorrechte. Nur einzelne Systemfunktionen
  (z. B. HKLM-Grafikeinstellungen) weisen explizit auf Admin-Rechte hin.

3. SCHNELLSTART (PYTHON)
------------------------
1. ZIP komplett entpacken und den Ordner "TWEAK_CONTROL" oeffnen.
2. Doppelklick auf "install_requirements.bat".
3. In diesem Ordner starten: python Main.py

Unter Windows startet die App direkt in einem nativen Fenster mit dunkler
Titelleiste. Die Diagramme zeigen echte Messwerte aus der aktuellen Sitzung.
Messwerte werden nicht auf die Festplatte geschrieben.
Die vorhandenen Windows-Werkzeuge oeffnen sich bei Bedarf in eigenen Fenstern.
"Jetzt optimieren" oeffnet FPS Boost, ohne Einstellungen automatisch anzuwenden.
Kein WebView2 und keine Sonderargumente mehr noetig: einfach python Main.py

4. EIGENE WINDOWS-EXE & NATIVE C-ANIMATIONEN ERSTELLEN
------------------------------------------------------
1. Optional (empfohlen, fuer die Start-Animation in nativer Geschwindigkeit):
   Starte "native_c\build_native_c.bat" (oder oeffne "native_c\CMakeLists.txt"
   bzw. "native_c\TWEAK_CONTROL_Anim.vcxproj" in Visual Studio mit installierter
   Workload "Desktopentwicklung mit C++"). Dabei entsteht native_c\tc_anim.dll.
   Ohne DLL laeuft die eingebaute Python-Animation automatisch als Fallback.
2. Doppelklick auf "build.bat"
3. Das Skript baut automatisch native_c\tc_anim.dll (sofern Visual Studio
   vorhanden), installiert alle Pakete aus requirements.txt und erstellt mit
   PyInstaller die eigenstaendige Anwendung.
4. Nach Abschluss liegt die fertige Datei unter:
   dist\TWEAK_CONTROL.exe

5. SICHERHEIT & BACKUPS
-----------------------
- Vor jeder Aenderung an Windows-Einstellungen oder Fortnite-Konfigurationen
  erstellt TWEAK / CONTROL automatisch ein zeitgestempeltes Backup im Ordner:
  backups\
- Es werden keine Spieldateien, DLLs oder Anti-Cheat-Komponenten veraendert.
- Es werden keine gefaehrlichen Registry-Eingriffe (Spannung/Takt/System-Kill)
  durchgefuehrt.
