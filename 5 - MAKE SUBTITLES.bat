@echo off
chcp 65001 >nul
title Making subtitles for YouTube
cd /d "%~dp0"
if not exist "python\python.exe" (echo Run "1 - SETUP" first. & pause & exit /b 1)
echo For all finished videos. No video is made again.
"python\python.exe" "app\make_video.py" --subtitles
echo.
echo The files are in the story folders: name-english.srt
pause
