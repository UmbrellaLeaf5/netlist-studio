@echo off
rem Instance c1 in block leaf refers to a missing block cell: one E201, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
