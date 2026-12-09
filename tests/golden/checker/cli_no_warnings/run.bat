@echo off
rem --no-warnings: W604 is not printed and not counted in the summary, E603 stays, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --no-warnings
echo exit code: %ERRORLEVEL%
