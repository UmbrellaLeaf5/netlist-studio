@echo off
rem Cycle of three blocks a -> b -> c -> a: one E301 with the whole path, on the closing inst line, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
