@echo off
rem All checks: sub on a primitive name gives E403 only, no E201; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
