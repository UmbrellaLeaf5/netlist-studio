@echo off
rem Example 1 from the requirements (flat netlist): no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
