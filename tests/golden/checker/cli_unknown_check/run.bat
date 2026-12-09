@echo off
rem Unknown check in --checks (nets instead of net): a message listing the valid checks, exit code 2.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --checks pin,nets
echo exit code: %ERRORLEVEL%
