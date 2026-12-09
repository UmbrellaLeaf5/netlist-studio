@echo off
rem E503: external pin a is listed twice in block main; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin
echo exit code: %ERRORLEVEL%
