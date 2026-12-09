@echo off
rem Lock left by a crashed editor: after confirmation it is removed, file opened.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net other-crash answer yes open lock
echo exit code: %ERRORLEVEL%
