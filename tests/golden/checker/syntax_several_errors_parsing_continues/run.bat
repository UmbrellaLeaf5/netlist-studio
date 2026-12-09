@echo off
rem Syntax errors of several kinds: bad lines are skipped, parsing goes on, other checks see the rest, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
