@echo off
rem Voice Studio AI: prepara (so na primeira vez) e abre no navegador. Windows 10/11.
setlocal
cd /d "%~dp0"
if "%VOICE_STUDIO_HOME%"=="" (set "CASA=%USERPROFILE%\.voice-studio-ai") else (set "CASA=%VOICE_STUDIO_HOME%")
set "AMB=%CASA%\venvs\app"
set "PY=%AMB%\Scripts\python.exe"
where ffmpeg >nul 2>nul || (echo Falta o FFmpeg. Rode: winget install Gyan.FFmpeg  Depois feche e abra esta janela. & pause & exit /b 1)
where uv >nul 2>nul || (echo Falta o uv, gerenciador de Python gratuito. Rode: winget install astral-sh.uv  Depois feche e abra esta janela. & pause & exit /b 1)
if not exist "%PY%" (
  echo Preparando o estudio, so na primeira vez...
  uv venv -q --python 3.12 "%AMB%" || (pause & exit /b 1)
)
fc /b backend\requirements.txt "%AMB%\.requisitos" >nul 2>nul || (
  uv pip install -q --python "%PY%" -r backend\requirements.txt || (pause & exit /b 1)
  copy /y backend\requirements.txt "%AMB%\.requisitos" >nul
)
cd backend
"%PY%" -m vsa %*
if errorlevel 1 pause
