@echo off
rem Block leaf is defined twice: E203 on the second definition, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
