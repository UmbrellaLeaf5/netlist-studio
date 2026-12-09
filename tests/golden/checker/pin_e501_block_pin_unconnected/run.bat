@echo off
rem E501: external pin y of block main is not connected; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
