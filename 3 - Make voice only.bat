@echo off
chcp 65001 >nul
if not exist "%~dp0python\python.exe" (echo Run "1 - SETUP" first. & pause & exit /b 1)
"%~dp0python\python.exe" "%~dp0app\make_video.py" --voice-only %* && start "" "%~dp0videos"
pause
