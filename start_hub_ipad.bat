@echo off
cd /d "%~dp0"
rem Same hub, but your iPad can join over Tailscale (secret key link printed below)
python server.py --lan
pause
