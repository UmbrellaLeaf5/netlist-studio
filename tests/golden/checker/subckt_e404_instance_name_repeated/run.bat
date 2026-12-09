@echo off
rem E404: instance name g1 is used twice; one E404, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c subckt
echo exit code: %ERRORLEVEL%
