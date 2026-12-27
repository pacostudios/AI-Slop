@echo off
chcp 65001 >nul
title One Minute: 3 parts and the full video
cd /d "%~dp0"
if not exist "python\python.exe" (echo Run "1 - SETUP" first. & pause & exit /b 1)
for %%S in (21-one-minute-1 22-one-minute-2 23-one-minute-3 24-one-minute-full) do (
  echo.
  echo === %%S ===
  "python\python.exe" "app\make_video.py" "%%S" --skip-live
  if errorlevel 1 (echo. & echo NOT MADE: %%S. Send a screenshot of this window. & pause & exit /b 1)
)
echo.
echo READY. The videos are in the folders stories\21, 22, 23 and 24.
start "" "%~dp0stories"
pause
