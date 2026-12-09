@echo off
rem All form options at once: each becomes its CLI option, extra args go last.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% args state.json
echo exit code: %ERRORLEVEL%
