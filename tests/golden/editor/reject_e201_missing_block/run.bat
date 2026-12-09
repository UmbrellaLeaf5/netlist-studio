@echo off
rem Subcircuit of a missing block: document rejected (E201).
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open
echo exit code: %ERRORLEVEL%
