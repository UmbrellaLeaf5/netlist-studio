@echo off
rem Clean netlist: only the summary line, code 0, dialog says no errors.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% run state.json
echo exit code: %ERRORLEVEL%
