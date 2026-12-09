@echo off
rem Autosave writes the accepted change to .net, schematic and history.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open add-inst main r2 prim resistor autosave net files
echo exit code: %ERRORLEVEL%
