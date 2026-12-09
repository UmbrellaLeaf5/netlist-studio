@echo off
rem The root block is named other and is given with --top other: no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% --top other input.net
echo exit code: %ERRORLEVEL%
