@echo off
rem Diagnostics of four checks are sorted by line, not by the order of checks (syntax, hierarchy, pin, net), exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
