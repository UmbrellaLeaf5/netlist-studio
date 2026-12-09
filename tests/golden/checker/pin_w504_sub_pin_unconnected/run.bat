@echo off
rem W504: sub pin u1.b is not connected; E502 then W504, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
