@echo off
rem Example 2 from the requirements (hierarchical): accepted, saved text per 2.3.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open save net
echo exit code: %ERRORLEVEL%
