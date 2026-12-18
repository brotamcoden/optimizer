@echo off
setlocal enabledelayedexpansion
title TWEAK / CONTROL - Pakete installieren

set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
cd /d "%APP_DIR%"

echo ==================================================
echo   TWEAK / CONTROL - Abhaengigkeiten installieren
echo ==================================================
echo.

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
echo Bitte installieren Sie Python 3.10+ von https://www.python.org/downloads/
echo und aktivieren Sie "Add Python to PATH".
pause
exit /b 1

:python_ready
"%PYTHON_EXE%" %PYTHON_ARGS% --version
echo.
echo Aktualisiere pip...
"%PYTHON_EXE%" %PYTHON_ARGS% -m pip install --upgrade pip >nul 2>nul

echo Installiere Pakete aus requirements.txt...
"%PYTHON_EXE%" %PYTHON_ARGS% -m pip install --upgrade -r "%APP_DIR%\requirements.txt"
if %errorlevel% neq 0 goto :pip_failed

echo.
echo [OK] Alle Abhaengigkeiten wurden erfolgreich installiert.
echo Starte die App direkt mit: "%PYTHON_EXE%" %PYTHON_ARGS% Main.py
echo Oder erstelle eine EXE mit: build.bat
pause
exit /b 0

:pip_failed
echo [FEHLER] Paketinstallation fehlgeschlagen.
pause
exit /b 1

:try_exe
if defined PYTHON_EXE goto :eof
if not exist "%~1" goto :eof
"%~1" -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>nul
if %errorlevel% equ 0 set "PYTHON_EXE=%~1"
goto :eof
