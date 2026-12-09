@echo off
rem Tabs and extra blanks between elements, in indents and at line ends: no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
