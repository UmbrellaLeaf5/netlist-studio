@echo off
rem E503: pin a is listed twice in the primitive line; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
