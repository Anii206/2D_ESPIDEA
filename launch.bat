@echo off
@chcp 65001 > nul
title ESPIDEA — Architectural Floor Plan & BLE Indoor Positioning Studio
color 0B
cls

:menu
cls
echo =======================================================================
echo     ESPIDEA — ARCHITECTURAL STUDIO & BLE INDOOR POSITIONING SIMULATOR
echo =======================================================================
echo.
echo   [1] Launch Studio (2D Floor Plan Editor & Live BLE Simulator)
echo   [2] Export Architectural Vector Assets (SVG)
echo   [3] Run Floor Plan Diagnostics & Schema Validation
echo   [4] Exit
echo.
echo =======================================================================
set /p choice="Select Option (1-4) [Default: 1]: "

if "%choice%"=="" set choice=1
if "%choice%"=="1" goto launch_app
if "%choice%"=="2" goto export_assets
if "%choice%"=="3" goto validate_plan
if "%choice%"=="4" goto end

echo Invalid selection, please choose between 1 and 4.
timeout /t 2 > nul
goto menu

:launch_app
cls
echo =======================================================================
echo Starting ESPIDEA Studio (PyQt6 High-Performance Canvas)...
echo =======================================================================
echo.
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Application exited with error code %ERRORLEVEL%.
    echo Trying fallback launcher...
    py main.py
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo [ERROR] Failed to start. Please ensure PyQt6 is installed:
        echo   pip install PyQt6
        echo.
        pause
    )
)
goto menu

:export_assets
cls
echo =======================================================================
echo Exporting Architectural Vector Assets (SVG)...
echo =======================================================================
echo.
python export_assets.py
if %ERRORLEVEL% NEQ 0 (
    py export_assets.py
)
echo.
echo Press any key to return to menu...
pause > nul
goto menu

:validate_plan
cls
echo =======================================================================
echo Running Floor Plan Diagnostics & Topology Validation...
echo =======================================================================
echo.
python -c "import sys, os; sys.stdout.reconfigure(encoding='utf-8'); from espidea.io import load_json, validate_floor_plan; layout_path = 'my_building_layout.json'; data = load_json(layout_path) if os.path.exists(layout_path) else None; print(validate_floor_plan(data['rooms'], data['corridors'], data['doors'], width=data['width'], depth=data['depth']).summary_text()) if data else print('No saved layout file found (my_building_layout.json).')"
echo.
echo Press any key to return to menu...
pause > nul
goto menu

:end
echo.
echo Thank you for using ESPIDEA Architectural Studio!
timeout /t 2 > nul
exit
