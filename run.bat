@echo off
title HostelCare Application

cd /d "%~dp0"

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting HostelCare...
python app.py

pause
