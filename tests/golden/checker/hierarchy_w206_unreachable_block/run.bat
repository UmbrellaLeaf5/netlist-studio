@echo off
rem Block spare is not used from main: warning W206, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
