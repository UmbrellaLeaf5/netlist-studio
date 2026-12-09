@echo off
rem With --lenient-primitives the undeclared primitive RES is warning W202, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% --lenient-primitives input.net
echo exit code: %ERRORLEVEL%
