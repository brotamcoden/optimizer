@echo off
setlocal enabledelayedexpansion
title TWEAK / CONTROL - Windows EXE Build

set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
cd /d "%APP_DIR%"

echo ==================================================
echo   TWEAK / CONTROL - EXE Builder (PyInstaller)
echo ==================================================
echo Arbeitsverzeichnis: %APP_DIR%
echo.

REM 1. Echten Python-Interpreter finden (keinen Windows-Store-Stub)
set "PYTHON_EXE="
set "PYTHON_ARGS="

for /f "delims=" %%p in ('where python 2^>nul') do (
    if not defined PYTHON_EXE call :try_exe "%%~p"
)
if defined PYTHON_EXE goto :python_ready

py -3 -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>nul
if %errorlevel% equ 0 (
    set "PYTHON_EXE=py"
    set "PYTHON_ARGS=-3"
    goto :python_ready
)

for /d %%d in ("%LocalAppData%\Programs\Python\Python3*") do (
    if not defined PYTHON_EXE call :try_exe "%%~d\python.exe"
)
if defined PYTHON_EXE goto :python_ready

for /d %%d in ("%ProgramFiles%\Python3*") do (
    if not defined PYTHON_EXE call :try_exe "%%~d\python.exe"
)
if defined PYTHON_EXE goto :python_ready

echo [FEHLER] Kein funktionsfaehiges Python 3 gefunden!
echo Bitte installiere Python 3.10+ von https://www.python.org/downloads/
echo und aktiviere "Add Python to PATH".
pause
exit /b 1

:python_ready
echo [1/6] Python gefunden:
"%PYTHON_EXE%" %PYTHON_ARGS% --version
echo.

REM 2. Benoetigte Pakete installieren
echo [2/6] Pruefe und installiere benoetigte Pakete...
"%PYTHON_EXE%" %PYTHON_ARGS% -m pip install --upgrade pip >nul 2>nul
"%PYTHON_EXE%" %PYTHON_ARGS% -m pip install --upgrade -r "%APP_DIR%\requirements.txt"
if %errorlevel% neq 0 goto :pip_failed
echo.

REM 3. Native Visual Studio C Animation DLL bauen (optional, falls MSVC installiert)
echo [3/6] Pruefe Visual Studio C-Animations-Engine (tc_anim.dll)...
if not exist "%APP_DIR%\native_c\build_native_c.bat" goto :skip_native_c
pushd "%APP_DIR%\native_c"
call "%APP_DIR%\native_c\build_native_c.bat"
if %errorlevel% neq 0 echo [HINWEIS] MSVC nicht aktiv oder C-Build uebersprungen - nutze Python High-Refresh-Fallback.
popd
:skip_native_c
cd /d "%APP_DIR%"
echo.

REM 4. Icon generieren falls nicht vorhanden
echo [4/6] Pruefe App-Icon...
if not exist "%APP_DIR%\assets\icons" mkdir "%APP_DIR%\assets\icons"
if not exist "%APP_DIR%\assets\icons\tweak_control.ico" (
    "%PYTHON_EXE%" %PYTHON_ARGS% "%APP_DIR%\assets\icons\generate_icon.py"
)
if not exist "%APP_DIR%\assets\icons\tweak_control.ico" (
    echo [HINWEIS] Icon konnte nicht generiert werden - Build laeuft ohne Icon weiter.
)

set "ICON_ARG="
if exist "%APP_DIR%\assets\icons\tweak_control.ico" set ICON_ARG=--icon="%APP_DIR%\assets\icons\tweak_control.ico"

REM 5. Vorherige Build-Artefakte bereinigen
echo [5/6] Bereinige alte Build-Ordner...
if exist "%APP_DIR%\build" rmdir /s /q "%APP_DIR%\build"
if exist "%APP_DIR%\dist\TWEAK_CONTROL.exe" del /f /q "%APP_DIR%\dist\TWEAK_CONTROL.exe"

REM 6. PyInstaller ausfuehren
echo [6/6] Erstelle Standalone-EXE im Ordner dist\ ...
"%PYTHON_EXE%" %PYTHON_ARGS% -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name "TWEAK_CONTROL" ^
    --collect-all customtkinter ^
    --collect-submodules modules ^
    --hidden-import psutil ^
    --hidden-import PIL ^
    --hidden-import PIL.Image ^
    --add-data "assets;assets" ^
    --add-data "modules;modules" ^
    --add-data "native_c;native_c" ^
    %ICON_ARG% ^
    "%APP_DIR%\Main.py"

if %errorlevel% neq 0 goto :pyinstaller_failed

if not exist "%APP_DIR%\backups" mkdir "%APP_DIR%\backups"

echo.
echo ==================================================
echo   BUILD ERFOLGREICH ABGESCHLOSSEN!
echo   Die fertige Datei liegt unter: dist\TWEAK_CONTROL.exe
echo   Sie kann ohne installiertes Python gestartet werden.
echo ==================================================
pause
exit /b 0

:pip_failed
echo [FEHLER] Installation der requirements.txt fehlgeschlagen.
pause
exit /b 1

:pyinstaller_failed
echo.
echo [FEHLER] PyInstaller-Build fehlgeschlagen.
echo Falls eine alte TWEAK_CONTROL.exe noch geoeffnet ist, bitte schliessen und erneut versuchen.
pause
exit /b 1

:try_exe
if defined PYTHON_EXE goto :eof
if not exist "%~1" goto :eof
"%~1" -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>nul
if %errorlevel% equ 0 set "PYTHON_EXE=%~1"
goto :eof
