@echo off
REM SentinelAI one-click launcher (Windows). Double-click this file.
REM First run: creates a virtual environment and installs every package (a few minutes).
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer from python.org
    echo and tick "Add Python to PATH" during setup, then run this file again.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
)

call ".venv\Scripts\activate.bat"
python -m pip install --quiet --upgrade pip
echo Checking packages...
python -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo.
    echo Package installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

echo Starting SentinelAI... the browser will open by itself.
python -m streamlit run app.py
pause
