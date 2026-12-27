@echo off
rem GNOMON launcher. Double-click to play from the title screen.
rem Optional: play.bat 3   -> start directly at hour 3 (0 = Dawn ... 5 = Night, 6-10 = Book II)
cd /d "%~dp0"
if not defined GODOT set "GODOT=%~dp0..\..\.godot-engine\godot.exe"
if not exist "%GODOT%" set "GODOT=godot"
if "%~1"=="" (
    start "" "%GODOT%" --path .
) else (
    start "" "%GODOT%" --path . -- --level=%~1
)
