@echo off
rem Diamond: cell is reached from main by two paths and used twice in right; not a cycle, no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
