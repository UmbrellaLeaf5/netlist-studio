@echo off
rem Opened file is locked (1.8); after closing the window the lock is gone.
setlocal
cd /d "%~dp0"
call ..\common.bat
%EDITOR_DRIVER% input.net open lock close lock files
echo exit code: %ERRORLEVEL%
