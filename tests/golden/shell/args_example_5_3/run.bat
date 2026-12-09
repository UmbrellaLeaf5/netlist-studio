@echo off
rem Example of interfaces.md 5.3: build_args gives exactly the listed arguments.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% args state.json
echo exit code: %ERRORLEVEL%
