@echo off
setlocal

cd /d "%~dp0"

echo Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

echo.
echo Building executable...
python -m PyInstaller ^
  --onefile ^
  --windowed ^
  --name "VideoToAudio" ^
  --collect-all imageio_ffmpeg ^
  --hidden-import imageio_ffmpeg ^
  app.py

if errorlevel 1 exit /b 1

echo.
echo Build complete: dist\VideoToAudio.exe
pause
