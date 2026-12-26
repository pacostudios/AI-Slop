@echo off
chcp 65001 >nul
title Making all short videos (09 to 20)
cd /d "%~dp0"
if not exist "python\python.exe" (echo Run "1 - SETUP" first. & pause & exit /b 1)
set BAD=
for /d %%S in ("stories\09-*" "stories\1?-*" "stories\20-*") do call :one "%%~nxS"
echo.
if defined BAD (echo NOT MADE:%BAD% & echo Send a screenshot of this window. Run this again to retry only those.) else (echo ALL READY: each video is inside its own folder in "stories".)
pause
exit /b
:one
if exist "stories\%~1\%~1.mp4" (echo Already made: %~1 & exit /b)
echo.
echo ===== %~1 =====
"python\python.exe" "app\make_video.py" "%~1"
if errorlevel 1 set BAD=%BAD% %~1
exit /b
