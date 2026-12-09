@echo off
rem E601: net n2 is not declared, but pin b and r1.q use it; one E601 on each of the two lines, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
