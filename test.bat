@echo off
rem Run all Netlist Studio tests on Windows, without the build (see build.bat):
rem   1. environment with group dev: uv sync --locked, or venv and pip
rem      when uv is not installed;
rem   2. all tests with python -m pytest: unit tests and golden
rem      command-line tests in tests\golden.
rem
rem Usage from any folder:  test.bat [pytest options]
rem
rem Environment variables:
rem   UV_PROJECT_ENVIRONMENT  virtual environment folder, default .venv in
rem                           the repository root; uv reads it too
rem   PYTHON                  command that creates the environment without uv,
rem                           default "py -3" or python; Python 3.11+
rem   QT_QPA_PLATFORM         default offscreen: tests open no windows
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
rem --inexact keeps the build group packages installed by build.bat.
uv sync --locked --inexact --group dev
if errorlevel 1 exit /b 1
goto tests

:pip_env
if exist "%PY%" goto pip_install
if not defined PYTHON call :find_python
%PYTHON% -m venv "%VENV%"
if errorlevel 1 exit /b 1
:pip_install
"%PY%" packaging\requirements.py dev > "%VENV%\requirements.txt"
if errorlevel 1 exit /b 1
"%PY%" -m pip install --quiet -r "%VENV%\requirements.txt"
if errorlevel 1 exit /b 1

:tests
echo == 2. Tests
if not defined QT_QPA_PLATFORM set "QT_QPA_PLATFORM=offscreen"
"%PY%" -m pytest %*
if errorlevel 1 exit /b 1
exit /b 0

:find_python
rem The py launcher is installed with Python from python.org by default.
where py >nul 2>nul
if errorlevel 1 (set "PYTHON=python") else (set "PYTHON=py -3")
exit /b 0
