@echo off
rem Edit by commands: add block and instance, undo both, redo one, save.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open add-block amp add-inst main r2 prim resistor undo undo redo save net history
echo exit code: %ERRORLEVEL%
