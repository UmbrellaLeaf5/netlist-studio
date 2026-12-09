@echo off
rem A comment after the elements of any line is not read: no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
