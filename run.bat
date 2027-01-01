@echo off
title TGSRTC Mithra AI - Bus Enquiry Server
cd /d "%~dp0"
echo Starting TGSRTC Mithra AI at http://localhost:8080 ...
start "" http://localhost:8080
python server.py
pause
