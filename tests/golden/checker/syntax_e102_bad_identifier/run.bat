@echo off
rem Net name n-3 is not an identifier: one E102, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
