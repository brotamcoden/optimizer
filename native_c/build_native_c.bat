@echo off
setlocal enabledelayedexpansion
title TWEAK / CONTROL - Native C Animations-DLL

set "NATIVE_DIR=%~dp0"
if "%NATIVE_DIR:~-1%"=="\" set "NATIVE_DIR=%NATIVE_DIR:~0,-1%"
cd /d "%NATIVE_DIR%"

echo ==================================================
echo   Baut tc_anim.dll (Visual Studio C-Engine)
echo ==================================================

REM cl.exe aus Visual Studio Umgebung suchen
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
set "VS_PATH="
if exist "%VSWHERE%" (
    for /f "usebackq tokens=*" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VS_PATH=%%i"
)

if defined VS_PATH (
    call "%VS_PATH%\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
) else (
    where cl >nul 2>nul
    if errorlevel 1 (
        echo [HINWEIS] Visual Studio C++ Build Tools nicht gefunden.
        echo Download: https://visualstudio.microsoft.com/de/downloads/ ^("Desktopentwicklung mit C++"^)
        exit /b 1
    )
)

if not exist "%NATIVE_DIR%\build" mkdir "%NATIVE_DIR%\build"

cl /nologo /O2 /LD /EHsc /W3 ^
   /Fe:"%NATIVE_DIR%\build\tc_anim.dll" ^
   /Fo:"%NATIVE_DIR%\build\tc_anim.obj" ^
   user32.lib gdi32.lib dwmapi.lib ^
   "%NATIVE_DIR%\tc_anim.c"

if errorlevel 1 (
    echo [FEHLER] C-Kompilierung fehlgeschlagen.
    exit /b 1
)

if not exist "%NATIVE_DIR%\tc_anim.dll" copy /y "%NATIVE_DIR%\build\tc_anim.dll" "%NATIVE_DIR%\tc_anim.dll" >nul
echo [OK] tc_anim.dll erstellt.
exit /b 0
