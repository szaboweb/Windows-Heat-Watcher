@echo off
pushd "%~dp0"
echo ===========================================
echo Teszt mappa es fajlok helyreallitasa...
echo ===========================================

if not exist "tests" (
    mkdir tests
    echo [+] 'tests' mappa sikeresen letrehozva.
)

if exist "test_models.py" (
    move test_models.py tests\ >nul
    echo [+] 'test_models.py' atmozgatva a 'tests' mappaba.
)

if exist "__init__.py" (
    move __init__.py tests\ >nul
    echo [+] '__init__.py' atmozgatva a 'tests' mappaba.
)

echo ===========================================
echo Kesz! Minden a helyere kerult. Most mar futtathatod a run_checks.bat-ot.
pause
popd