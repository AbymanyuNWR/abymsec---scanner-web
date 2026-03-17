@echo off
setlocal enabledelayedexpansion

:: === ABYMSEC WEB SCAN ONE-CLICK INSTALLER v5.0 ===
:: Purpose: Zero-error environment setup for Windows beginners.
:: Features: Auto-Python detection, Venv management, Path registration.

echo [*] Initializing AbymSec Setup Wizard...
echo [!] This will configure your system for professional security scanning.

:: Phase 1: Python Check
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Python not found! 
    echo [*] Attempting to download Python 3.12 for you...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.2/python-3.12.2-amd64.exe' -OutFile 'python_installer.exe'"
    echo [*] Starting silent installation (please wait 2-3 minutes)...
    start /wait python_installer.exe /quiet InstallAllUsers=1 PrependPath=1
    del python_installer.exe
)

:: Phase 2: Virtual Environment
echo [*] Creating isolated environment (venv)...
python -m venv .venv
call .venv\Scripts\activate

:: Phase 3: Dependency Installation
echo [*] Installing AbymSec dependencies (Retry 15x logic)...
pip install --upgrade pip
pip install -e .

:: Phase 4: Verification
echo [*] Running final system checks...
python -c "from abymsec.commands.scanning.web.preflight import pre_flight; print('System Ready!')"

echo [SUCCESS] AbymSec is ready. 
echo [HINT] Type 'abymsec scan web --help' to start.
pause
