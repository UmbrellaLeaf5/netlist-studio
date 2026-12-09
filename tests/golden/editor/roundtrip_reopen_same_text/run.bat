@echo off
rem Reopening the saved file and saving again gives the same text.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open save net close open save net
echo exit code: %ERRORLEVEL%
