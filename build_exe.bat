@echo off
pushd "%~dp0"
echo ===========================================
echo Windows-Heat-Watcher EXE Keszito
echo ===========================================

echo [1/2] PyInstaller telepitese (ha meg nincs meg)...
python -m pip install pyinstaller

echo [2/2] EXE generalasa...
python -m PyInstaller --noconfirm --onefile --noconsole --paths "src\poc-prototype" --name "Windows-Heat-Watcher" "src\poc-prototype\main.py"

echo ===========================================
echo Kesz! Az EXE fajl a 'dist' mappaban talalhato.
pause
popd