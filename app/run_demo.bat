@echo off
cd /d "%~dp0.."
set PYTHONIOENCODING=utf-8
.venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501
pause

