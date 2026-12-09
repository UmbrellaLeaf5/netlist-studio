@echo off
rem --max-errors 1: E502 stays with W504 on the same line, the warning refines E502 and is not counted; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --max-errors 1
echo exit code: %ERRORLEVEL%
