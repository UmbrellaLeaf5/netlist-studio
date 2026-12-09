@echo off
rem Unknown option in extra arguments: code 2, dialog shows bad arguments.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% run state.json
echo exit code: %ERRORLEVEL%
