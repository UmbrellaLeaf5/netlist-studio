@echo off
rem E503: pin g1.a of instance g1 is listed twice; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
