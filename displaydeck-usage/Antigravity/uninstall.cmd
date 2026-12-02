@echo off
rem DisplayDeck - Antigravity usage add-on: uninstall (double-click). See README.md.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0uninstall.ps1" %*
echo.
pause
