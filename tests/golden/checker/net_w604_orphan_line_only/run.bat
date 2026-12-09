@echo off
rem Net n3 is used only by line rr.p, and there is no instance rr. The line counts as a connection: W604 naming rr.p, not E603;
rem the line itself gets E405 (subckt), no E601, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
