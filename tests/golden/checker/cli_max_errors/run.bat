@echo off
rem --max-errors 2: the first two of three E603 are printed, two errors in the summary, exit code 1. First a run without the limit.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
%CHECKER% input.net --max-errors 2
echo exit code: %ERRORLEVEL%
