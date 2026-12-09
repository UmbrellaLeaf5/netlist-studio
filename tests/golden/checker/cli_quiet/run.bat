@echo off
rem -q: only the summary line instead of the report, exit code 1 as without -q.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -q
echo exit code: %ERRORLEVEL%
