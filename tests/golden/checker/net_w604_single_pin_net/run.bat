@echo off
rem W604: net tap is connected to pin r1.q only; W604 on line "net tap", a warning, so exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
