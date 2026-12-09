@echo off
rem E401: instance u1 lacks pins b and y; one E401 per pin, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c subckt
echo exit code: %ERRORLEVEL%
