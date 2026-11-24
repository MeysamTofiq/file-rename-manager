@echo off
chcp 65001 >nul
echo === Installing requirements ===
pip install -r requirements.txt

echo === Building EXE ===
pyinstaller --noconfirm --onefile --windowed ^
  --name "ImageManager" ^
  --collect-all customtkinter ^
  --add-data "BNazanin.ttf;." ^
  image_manager.py

echo.
echo Done. Output: dist\ImageManager.exe
pause
