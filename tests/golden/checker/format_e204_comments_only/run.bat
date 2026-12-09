@echo off
rem A file of comments and blank lines only reads as empty: the only error is E204, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
