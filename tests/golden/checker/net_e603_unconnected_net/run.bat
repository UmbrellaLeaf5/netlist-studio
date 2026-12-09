@echo off
rem E603: net spare is declared but not connected to any pin; E603 on line "net spare", exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
