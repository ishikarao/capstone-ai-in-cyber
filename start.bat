@echo off
docker compose up --build -d
if errorlevel 1 exit /b 1
echo Sentinel AI dashboard: http://localhost:8501
echo Sentinel AI API docs: http://localhost:8000/docs

