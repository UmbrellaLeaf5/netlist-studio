@echo off
rem Build Netlist Studio on Windows:
rem   1. environment with groups dev and build: uv sync --locked, or venv
rem      and pip when uv is not installed;
rem   2. all tests with python -m pytest: unit tests and golden tests;
rem   3. PyInstaller build from packaging\netlist-studio.spec: folder
rem      dist\netlist-studio\ with netlist-shell.exe, netlist-editor.exe,
rem      netlist-checker.exe and the shared dependency folder _internal\;
rem   4. golden tests of the checker against the built netlist-checker.exe.
rem
rem Usage from any folder:  build.bat
rem
rem Environment variables are the same as in test.bat: UV_PROJECT_ENVIRONMENT,
rem PYTHON, QT_QPA_PLATFORM.
rem
rem Stops at the first error with a non-zero exit code.
rem This file must stay ASCII: cmd reads it in the OEM code page.
setlocal
cd /d "%~dp0"

set "VENV=.venv"
if defined UV_PROJECT_ENVIRONMENT set "VENV=%UV_PROJECT_ENVIRONMENT%"
set "PY=%VENV%\Scripts\python.exe"

echo == 1. Environment: %VENV%
where uv >nul 2>nul
if errorlevel 1 goto pip_env
uv sync --locked --group dev --group build
if errorlevel 1 exit /b 1
goto tests

:pip_env
if exist "%PY%" goto pip_install
if not defined PYTHON call :find_python
%PYTHON% -m venv "%VENV%"
if errorlevel 1 exit /b 1
:pip_install
"%PY%" packaging\requirements.py dev build > "%VENV%\requirements.txt"
if errorlevel 1 exit /b 1
"%PY%" -m pip install --quiet -r "%VENV%\requirements.txt"
if errorlevel 1 exit /b 1

:tests
echo == 2. Tests
if not defined QT_QPA_PLATFORM set "QT_QPA_PLATFORM=offscreen"
"%PY%" -m pytest -q
if errorlevel 1 exit /b 1

echo == 3. Build: dist\netlist-studio\
"%PY%" -m PyInstaller --noconfirm --clean --log-level WARN packaging\netlist-studio.spec
if errorlevel 1 exit /b 1

echo == 4. Golden tests of the built checker
"%PY%" tests\golden\run_golden.py --checker dist\netlist-studio\netlist-checker.exe checker/
if errorlevel 1 exit /b 1

echo Done: dist\netlist-studio\
exit /b 0

:find_python
rem The py launcher is installed with Python from python.org by default.
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
exit /b 0
