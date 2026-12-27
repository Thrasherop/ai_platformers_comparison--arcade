@echo off
cd /d "%~dp0"
rem Python 3.11 is preferred: all the games' packages have ready-made builds for it.
py -3.11 -c "import tkinter" >nul 2>nul
if errorlevel 1 (
  start "" pyw -3 launcher.py
) else (
  start "" pyw -3.11 launcher.py
)
