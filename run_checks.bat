@echo off
pushd "%~dp0"
echo ===========================================
echo Windows-Heat-Watcher Minosegellenorzes
echo ===========================================

echo [1/4] Fuggosegek telepitese...
python -m pip install -r requirements-dev.txt

echo [2/4] Ruff futtatasa (Villamgyors linter)...
python -m ruff check src\poc-prototype tests

echo [3/4] MyPy futtatasa (Tipus ellenorzes)...
python -m mypy src\poc-prototype

echo [4/4] PyTest futtatasa (Egysegtesztek)...
python -m pytest tests -v

pause
popd