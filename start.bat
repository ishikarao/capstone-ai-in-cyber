@echo off
setlocal EnableExtensions
title Sentinel AI Launcher
cd /d "%~dp0"

echo ==================================================
echo              SENTINEL AI CAPSTONE
echo ==================================================
echo.

where docker >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Docker was not found.
  echo Install and start Docker Desktop, then run this file again.
  pause
  exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Docker Desktop is not running.
  echo Start Docker Desktop and wait until it is ready.
  pause
  exit /b 1
)

echo [1/3] Building and starting Sentinel AI...
docker compose up --build -d
if errorlevel 1 (
  echo [ERROR] Sentinel AI could not be started.
  echo Run: docker compose logs
  pause
  exit /b 1
)

echo [2/3] Waiting for the backend and dashboard...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$urls=@('http://localhost:8000/health','http://localhost:8501/_stcore/health'); foreach($url in $urls){$ready=$false; for($i=0;$i -lt 60;$i++){try{$r=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2; if($r.StatusCode -eq 200){$ready=$true;break}}catch{}; Start-Sleep -Seconds 1}; if(-not $ready){Write-Error ('Service did not become ready: '+$url);exit 1}}"
if errorlevel 1 (
  echo [ERROR] A service did not become healthy in time.
  docker compose ps
  pause
  exit /b 1
)

echo [3/3] Sentinel AI is ready.
echo.
echo SOC Dashboard:     http://localhost:8501
echo Demo Login Portal: http://localhost:8000/demo-target
echo API Documentation: http://localhost:8000/docs
echo.

if /I "%~1"=="--no-open" goto finished
start "Sentinel AI Dashboard" "http://localhost:8501"
start "Sentinel Demo Login" "http://localhost:8000/demo-target"

:finished
echo Use stop.bat when you want to stop Sentinel AI.
echo.
pause
endlocal
