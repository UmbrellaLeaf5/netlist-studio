@echo off
rem An empty file (0 bytes) is syntactically valid: the only error is E204, no block main, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
