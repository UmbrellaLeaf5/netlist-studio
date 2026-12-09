@echo off
rem Cycle a -> b -> a: document rejected (E301), lock released.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open lock
echo exit code: %ERRORLEVEL%
