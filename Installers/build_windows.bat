@echo off
REM Run this ON A WINDOWS PC inside the project folder.
REM Requires: Python 3.11+ from python.org (tick "Add to PATH"), Inno Setup 6 (optional).
python -m pip install --upgrade pyinstaller
pyinstaller Installers\MainLauncher.spec
echo Built: dist\CompleteBusinessSoftwareSuite.exe
where ISCC >nul 2>nul && ISCC Installers\installer.iss || echo Inno Setup not found - skipping installer, exe is ready in dist\
pause
