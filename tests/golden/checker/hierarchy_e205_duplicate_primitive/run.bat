@echo off
rem Primitive R is declared twice: E205 on the second declaration, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
