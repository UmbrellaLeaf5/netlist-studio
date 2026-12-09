@echo off
rem E403: instance g1 is sub, but AND is a primitive; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c subckt
echo exit code: %ERRORLEVEL%
