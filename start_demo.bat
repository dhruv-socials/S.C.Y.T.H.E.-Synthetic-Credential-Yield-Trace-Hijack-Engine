@echo off
cd /d "%~dp0"
start "Harbor & Finch local demo server" cmd /k python server.py
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8765/attacker.html"
