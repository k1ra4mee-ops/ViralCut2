@echo off
setlocal
set "ROOT=%~dp0"
if exist "%ROOT%.venv-win\Scripts\python.exe" (
    "%ROOT%.venv-win\Scripts\python.exe" -m viralcut %*
) else (
    python -m viralcut %*
)
exit /b %ERRORLEVEL%
