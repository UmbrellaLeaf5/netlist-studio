@echo off
rem File changed outside the editor: history discarded with warning W702.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open add-inst main r2 prim resistor save close edit-outside open history
echo exit code: %ERRORLEVEL%
