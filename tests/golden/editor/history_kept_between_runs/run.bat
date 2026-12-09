@echo off
rem Edit history survives a restart: undo is available after reopening.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open add-inst main r2 prim resistor save close open history
echo exit code: %ERRORLEVEL%
