@echo off
rem E503: pin a is listed twice in a library primitive; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin -p lib.net
echo exit code: %ERRORLEVEL%
