@echo off
rem Arguments from a hand-written Shell.conf: bools, comma list, a damaged field falls back to default.
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% args settings.ini
echo exit code: %ERRORLEVEL%
