@echo off
REM FIX_IMPORTS.bat
REM This script creates all missing __init__.py files
REM Double-click this file to run it

echo.
echo ========================================
echo   FIXING PYTHON IMPORTS
echo ========================================
echo.

REM Create __init__.py files
echo Creating __init__.py files...
echo.

type nul > core\__init__.py
if exist core\__init__.py (
    echo [OK] Created core\__init__.py
) else (
    echo [ERROR] Failed to create core\__init__.py
)

type nul > indicators\__init__.py
if exist indicators\__init__.py (
    echo [OK] Created indicators\__init__.py
) else (
    echo [ERROR] Failed to create indicators\__init__.py
)

type nul > ml\__init__.py
if exist ml\__init__.py (
    echo [OK] Created ml\__init__.py
) else (
    echo [ERROR] Failed to create ml\__init__.py
)

type nul > utils\__init__.py
if exist utils\__init__.py (
    echo [OK] Created utils\__init__.py
) else (
    echo [ERROR] Failed to create utils\__init__.py
)

type nul > config\__init__.py
if exist config\__init__.py (
    echo [OK] Created config\__init__.py
) else (
    echo [ERROR] Failed to create config\__init__.py
)

echo.
echo ========================================
echo   VERIFICATION
echo ========================================
echo.

REM Verify all files exist
if exist core\__init__.py (
    echo [OK] core\__init__.py exists
) else (
    echo [MISSING] core\__init__.py
)

if exist indicators\__init__.py (
    echo [OK] indicators\__init__.py exists
) else (
    echo [MISSING] indicators\__init__.py
)

if exist ml\__init__.py (
    echo [OK] ml\__init__.py exists
) else (
    echo [MISSING] ml\__init__.py
)

if exist utils\__init__.py (
    echo [OK] utils\__init__.py exists
) else (
    echo [MISSING] utils\__init__.py
)

if exist config\__init__.py (
    echo [OK] config\__init__.py exists
) else (
    echo [MISSING] config\__init__.py
)

echo.
echo ========================================
echo   DONE!
echo ========================================
echo.
echo Now run: python run_bot.py
echo.
pause
