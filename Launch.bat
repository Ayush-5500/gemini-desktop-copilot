@echo off
rem Starts Gemini Desktop Copilot without a console window. Run install.bat once first.
cd /d "%~dp0"
start "" pythonw app_gui.py
