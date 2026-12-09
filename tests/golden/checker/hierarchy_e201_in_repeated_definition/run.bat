@echo off
rem The repeated definition of leaf (E203) is checked too: its instance of a missing block gives E201, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
