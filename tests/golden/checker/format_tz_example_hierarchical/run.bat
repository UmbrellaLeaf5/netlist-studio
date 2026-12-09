@echo off
rem Example 2 from the requirements (hierarchical netlist): no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
