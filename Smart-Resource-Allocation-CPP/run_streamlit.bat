@echo off
cd /d "%~dp0"
py -m pip install -r streamlit_app\requirements.txt
py -m streamlit run streamlit_app\app.py
pause
