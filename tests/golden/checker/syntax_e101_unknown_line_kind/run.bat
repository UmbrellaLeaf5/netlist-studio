@echo off
rem A wire line is none of the line kinds of the format: one E101, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
