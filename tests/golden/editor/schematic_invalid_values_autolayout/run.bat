@echo off
rem Valid JSON with invalid values in .sch.json: opened, objects laid out automatically.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open layout
echo exit code: %ERRORLEVEL%
