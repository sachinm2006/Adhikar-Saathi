@echo off
echo =======================================================
echo Starting Adhikar Saathi Web App...
echo Motto: "Know your rights. Find your next step."
echo Adhikar Saathi - National Legal Aid & Statutory Guidance Platform
echo =======================================================
cd /d "%~dp0"
streamlit run streamlit_app.py
pause
