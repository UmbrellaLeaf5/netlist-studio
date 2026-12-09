@echo off
rem E402: instance g1 has pin c that AND does not have; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c subckt
echo exit code: %ERRORLEVEL%
