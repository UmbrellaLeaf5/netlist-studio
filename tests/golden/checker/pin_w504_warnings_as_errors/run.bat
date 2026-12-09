@echo off
rem W504 with -W: same output as without the flag, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin -W
echo exit code: %ERRORLEVEL%
