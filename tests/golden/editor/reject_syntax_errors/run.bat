@echo off
rem Syntax errors: document not opened, the panel lists E1xx errors.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open
echo exit code: %ERRORLEVEL%
