@echo off
rem A lone CR is not a line end (1.1): line 2 with CR is error E101.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open
echo exit code: %ERRORLEVEL%
