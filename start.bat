@echo off
cd /d C:\Users\m84as\Desktop\venture_factory_v261
call venv\Scripts\activate
for /f "tokens=1,2 delims==" %%a in (.env) do set %%a=%%b
streamlit run app.py