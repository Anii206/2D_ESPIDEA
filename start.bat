@echo off
title 2D ESPIDEA - First Floor Building GUI Launcher
color 0B
cls

echo ========================================================
echo        2D FIRST FLOOR BUILDING ARCHITECT LAUNCHER
echo ========================================================
echo.
echo  [1] Launch Native Desktop GUI App (Tkinter)
echo  [2] Generate Floor Plan SVG & Asset Exports
echo  [3] Exit
echo.
echo ========================================================
set /p choice="Enter your choice (1-3) [Default: 1]: "

if "%choice%"=="" set choice=1
if "%choice%"=="1" goto launch_gui
if "%choice%"=="2" goto generate_assets
if "%choice%"=="3" goto end

:launch_gui
cls
echo Starting Native Desktop GUI Application...
echo.
py floor_plan_gui.py
goto end

:generate_assets
cls
echo Generating Floor Plan Vector Assets...
echo.
py generate_floor_plan.py
echo.
echo Press any key to return to menu...
pause > nul
goto launch_gui

:end
echo.
echo Thank you for using 2D ESPIDEA Architect!
timeout /t 2 > nul
exit
