@echo off
title AIM COMPUTERS - Local Server & Cloudflare Tunnel
cd /d "%~dp0"
echo Starting AIM COMPUTERS Flask Server on http://127.0.0.1:5050 ...
start "AIM COMPUTERS Server" cmd /k "python app.py"
timeout /t 3 /nobreak >nul
echo Starting Cloudflare Tunnel (watch the new window for your https://*.trycloudflare.com URL)...
start "AIM COMPUTERS Cloudflare Tunnel" cmd /k "bin\cloudflared.exe tunnel --url http://127.0.0.1:5050 --no-autoupdate"
