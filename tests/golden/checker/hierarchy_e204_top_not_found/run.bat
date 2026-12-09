@echo off
rem --top names a block that does not exist: E204 with that name, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% --top mian input.net
echo exit code: %ERRORLEVEL%
