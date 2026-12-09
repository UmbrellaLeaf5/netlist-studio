@echo off
rem Example 2 of the format spec verbatim: its Russian comment on line 1 gives E108, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
