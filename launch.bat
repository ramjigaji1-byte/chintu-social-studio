@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Install Python 3.9+ first. & pause & exit /b 1)
python install_skills.py
if errorlevel 1 exit /b 1
python -m studio.dashboard --open-browser
pause
