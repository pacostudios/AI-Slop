cd /f/AI-Instagram/Environment/temp/pt/school; rm -rf app; cp -r /f/AI-Instagram/Roblox-Video-Setup/app .; [ -n "$BIG" ] && sed -i "s/(540, 960, 30) if small/(1080, 1920, 30) if small/" app/make_video.py
time timeout 170 /f/AI-Instagram/Environment/venv/Scripts/python.exe -X utf8 mk3.py $1 $2 $3
