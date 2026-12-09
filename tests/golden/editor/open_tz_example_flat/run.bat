@echo off
rem Example 1 from the requirements (flat): accepted, saved text per 2.3.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open save net
echo exit code: %ERRORLEVEL%
