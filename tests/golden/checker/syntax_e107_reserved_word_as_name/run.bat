@echo off
rem A net named prim: reserved word instead of an identifier, one E107, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
