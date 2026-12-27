@echo off
cd /d "%~dp0"
if not exist ..env\Scripts\python.exe (
  py -3 -m venv ..env
  ..env\Scripts\python.exe -m pip install -r ..equirements.txt
)
..env\Scripts\python.exe main.py
pause
