@echo off
rem All checks: pin g1.b is not mentioned; E401 only, no E502, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
