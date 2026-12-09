@echo off
rem No input file: a message with the file name and the reason in Russian (same on Linux and Windows), exit code 3.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% missing.net
echo exit code: %ERRORLEVEL%
