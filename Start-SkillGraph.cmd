@echo off
cd /d "%~dp0"
".sg\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 pause
