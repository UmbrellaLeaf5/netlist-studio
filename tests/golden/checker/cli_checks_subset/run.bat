@echo off
rem --checks pin,net: only E501 (pin) and E603 (net); no E201, check hierarchy is not run, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --checks pin,net
echo exit code: %ERRORLEVEL%
