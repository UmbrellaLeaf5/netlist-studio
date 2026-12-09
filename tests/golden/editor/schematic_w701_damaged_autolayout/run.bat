@echo off
rem Damaged schematic JSON: warning W701 and automatic layout.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open layout
echo exit code: %ERRORLEVEL%
