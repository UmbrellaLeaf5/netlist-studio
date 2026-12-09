@echo off
rem Extra arguments with quotes: a quoted path with spaces stays one argument.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% args state.json
echo exit code: %ERRORLEVEL%
