@echo off
rem Tabs, comments, any line order: saved text is normalized per 2.3.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open save net
echo exit code: %ERRORLEVEL%
