@echo off
rem Block leaf includes itself: one E301, the path goes from main to the closing instance, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
