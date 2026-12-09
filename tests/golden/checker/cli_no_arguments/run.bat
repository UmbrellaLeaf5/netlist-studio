@echo off
rem No arguments: usage and a message about the missing input FILE on stderr, exit code 2.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER%
echo exit code: %ERRORLEVEL%
