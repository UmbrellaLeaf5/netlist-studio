@echo off
rem -f json: one error and two warnings in one object {"file", "errors", "warnings", "diagnostics"}, diagnostics by line, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -f json
echo exit code: %ERRORLEVEL%
