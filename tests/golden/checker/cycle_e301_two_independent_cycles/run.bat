@echo off
rem Two independent cycles (a <-> b and a self loop of c): one E301 for each, in block order, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
