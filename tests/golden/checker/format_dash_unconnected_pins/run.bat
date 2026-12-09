@echo off
rem A dash in place of a net means not connected: E501 for pin a2, E502 for r1.b, no E601/E102, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
