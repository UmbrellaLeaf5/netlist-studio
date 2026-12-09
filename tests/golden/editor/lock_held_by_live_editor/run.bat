@echo off
rem File held by a running editor: cannot open, the lock stays with its owner.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net other-open open lock
echo exit code: %ERRORLEVEL%
