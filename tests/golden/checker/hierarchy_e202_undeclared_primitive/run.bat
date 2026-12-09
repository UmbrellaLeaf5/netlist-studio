@echo off
rem Instance r1 refers to an undeclared primitive RES: one E202, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
