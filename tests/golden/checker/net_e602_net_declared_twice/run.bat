@echo off
rem E602: "net n1" is repeated; one E602 on the repeated line naming both lines, no E603 or W604 for n1, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
