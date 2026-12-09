@echo off
rem Missing input file: read error, code 3, dialog shows a launch error.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% run state.json
echo exit code: %ERRORLEVEL%
