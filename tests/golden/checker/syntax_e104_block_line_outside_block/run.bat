@echo off
rem A net line before the first block: one E104, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
