@echo off
echo =======================================================
echo Starting Adhikar Saathi Web App (SLM + Voice-to-Voice)
echo Motto: "Know your rights. Find your next step."
echo =======================================================
cd /d "%~dp0"
where ollama >nul 2>nul
if %errorlevel%==0 (
    start /b ollama serve >nul 2>nul
)
if exist ".venv-slm\Scripts\python.exe" (
    ".venv-slm\Scripts\python.exe" app.py
) else (
    python app.py
)
pause
