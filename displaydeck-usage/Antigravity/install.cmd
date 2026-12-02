@echo off
rem DisplayDeck - Antigravity usage add-on: install (double-click). See README.md.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
echo.
pause
