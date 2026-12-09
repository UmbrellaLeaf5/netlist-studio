@echo off
rem A Cyrillic letter in a net name looks like Latin c: one E108, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
