@echo off
chcp 65001 >nul
title Making all videos that are new or changed
cd /d "%~dp0"
if not exist "python\python.exe" (echo Run "1 - SETUP" first. & pause & exit /b 1)
echo You can close this window and start it again later: finished videos are not made twice.
"python\python.exe" "app\make_video.py" --all
pause
