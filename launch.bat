@echo off
title ESPIDEA - Architectural Floor Plan Studio Launcher
color 0B
cls

echo ========================================================
echo        ESPIDEA - ARCHITECTURAL STUDIO LAUNCHER
echo ========================================================
echo.
echo  [1] Launch Desktop Application (Tkinter GUI)
echo  [2] Export Architectural Vector Assets (SVG)
echo  [3] Exit
echo.
echo ========================================================
set /p choice="Select Option (1-3) [Default: 1]: "

if "%choice%"=="" set choice=1
if "%choice%"=="1" goto launch_app
if "%choice%"=="2" goto export_assets
if "%choice%"=="3" goto end

:launch_app
cls
echo Starting ESPIDEA Architectural Desktop Application...
echo.
py main.py
goto end

:export_assets
cls
echo Exporting Architectural Vector Assets...
echo.
py export_assets.py
echo.
echo Press any key to return...
pause > nul
goto launch_app

:end
echo.
echo Thank you for using ESPIDEA Architectural Studio!
timeout /t 2 > nul
exit
