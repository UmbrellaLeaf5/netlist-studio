@echo off
rem Real checker via ProcessRunner on a file with errors: output, code 1, dialog result line.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% run state.json
echo exit code: %ERRORLEVEL%
