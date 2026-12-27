@echo off
cd /d "%~dp0"
py -m pip install --quiet --upgrade pip
py -m pip install --quiet -r requirements.txt
if errorlevel 1 goto fail
py control_elsayed.py
pause
exit /b
:fail
echo.
echo Could not install the required packages. Check your internet connection and that Python 3.10+ is installed.
pause
