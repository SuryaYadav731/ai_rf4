@echo off
set CONDA_EXE=C:\Users\Admin\radioconda\Scripts\conda.exe

if not exist "%CONDA_EXE%" (
    echo Conda executable not found at %CONDA_EXE%
    echo Please ensure Radioconda is installed.
    exit /b 1
)

echo Activating ai_rf environment...
"%CONDA_EXE%" run -n ai_rf python backend\startup.py
