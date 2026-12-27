@echo off
chcp 65001 >nul
title Making this video
for %%I in ("%~dp0.") do set "STORY=%%~nxI"
set "ROOT=%~dp0..\.."
if not exist "%ROOT%\python\python.exe" (echo Run "1 - SETUP" in the main folder first. & pause & exit /b 1)
"%ROOT%\python\python.exe" "%ROOT%\app\make_video.py" "%STORY%"
if errorlevel 1 (echo. & echo NOT MADE. Send a screenshot of this window. & pause & exit /b 1)
echo.
echo READY: %STORY%.mp4 is in this folder.
start "" "%~dp0%STORY%.mp4"
pause
