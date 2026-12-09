@echo off
rem Unclosed quote in extra arguments: no launch, message in Russian, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% args state.json
echo exit code: %ERRORLEVEL%
