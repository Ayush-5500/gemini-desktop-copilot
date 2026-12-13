@echo off
rem One-time setup: installs the Python packages the app needs.
cd /d "%~dp0"
python -m pip install -r requirements.txt
if not exist config.json copy config.example.json config.json >nul
echo.
echo Done. Double-click Launch.bat to start Gemini Desktop Copilot.
pause
