@echo off
REM 一键打包为独立 exe（需先 pip install -r requirements.txt）
python get_ffmpeg.py
pyinstaller --onefile --windowed --name "MP4转GIF" --add-binary "ffmpeg/ffmpeg.exe;." main.py
echo.
echo 打包完成，产物位于 dist\MP4转GIF.exe
pause
