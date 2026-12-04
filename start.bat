@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv
  .venv\Scripts\pip install -r requirements-desktop.txt
)
.venv\Scripts\python.exe desktop\main.py
pause