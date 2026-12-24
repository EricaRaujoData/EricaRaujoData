@echo off
rem Windows: clique duas vezes neste arquivo
cd /d "%~dp0"

py -3 --version >nul 2>&1
if not errorlevel 1 (
  py -3 orquestrar.py
  goto fim
)

python --version >nul 2>&1
if not errorlevel 1 (
  python orquestrar.py
  goto fim
)

echo Python 3 nao encontrado. Instale em https://www.python.org/downloads/
echo Na instalacao, marque a opcao "Add python.exe to PATH".

:fim
pause
