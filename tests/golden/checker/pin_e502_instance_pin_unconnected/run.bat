@echo off
rem E502: pin g1.b of a primitive instance is not connected; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
