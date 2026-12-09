@echo off
rem No primitive library -p: the message names the library, not the input file, exit code 3.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -p missing.lib
echo exit code: %ERRORLEVEL%
