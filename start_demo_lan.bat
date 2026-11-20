@echo off
cd /d "%~dp0"
start "Harbor & Finch LAN demo server" cmd /k python server.py --host 0.0.0.0
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8765/attacker.html"
echo.
echo On another device on the same trusted Wi-Fi/LAN, open the LAN URL printed in the server window.
echo Use that same LAN host URL for both the attack simulator and company dashboard.
echo Keep this server window open while demonstrating.
