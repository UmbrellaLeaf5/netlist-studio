@echo off
rem Cycle x -> y -> x is not reachable from main but still gives E301, path starts at x; only -c cycle, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% -c cycle input.net
echo exit code: %ERRORLEVEL%
