@echo off
setlocal
cd /d "%~dp0"

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Main app
pyinstaller --noconfirm --clean --onefile --windowed --name SafeScope --icon "assets\safescope.ico" --add-data "assets\safescope.ico;assets" run_app.py
if errorlevel 1 goto :err

REM Launcher: installs deps into app\runtime\deps and starts SafeScope
pyinstaller --noconfirm --clean --onefile --windowed --name SafeScope-Launcher --icon "assets\safescope.ico" --add-data "assets\safescope.ico;assets" launcher.py
if errorlevel 1 goto :err

REM Uninstaller: removes app data/deps inside app folder
pyinstaller --noconfirm --clean --onefile --windowed --name uninstall --icon "assets\safescope.ico" --add-data "assets\safescope.ico;assets" uninstall.py
if errorlevel 1 goto :err

copy /y requirements.txt dist\requirements.txt >nul
if not exist dist\assets mkdir dist\assets
copy /y assets\safescope.ico dist\assets\safescope.ico >nul
copy /y README.md dist\README.md >nul
copy /y LICENSE dist\LICENSE >nul

REM Convenient top-level shortcuts/copies for users
copy /y dist\SafeScope.exe .\SafeScope.exe >nul
copy /y dist\SafeScope-Launcher.exe .\SafeScope-Launcher.exe >nul
copy /y dist\uninstall.exe .\uninstall.exe >nul

echo.
echo Build complete. Files in dist:
echo   - SafeScope.exe
echo   - SafeScope-Launcher.exe
echo   - uninstall.exe
echo   - requirements.txt
echo Root copies created for convenience.
pause
exit /b 0

:err
echo.
echo Build failed.
pause
exit /b 1
