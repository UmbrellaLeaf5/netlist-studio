@echo off
rem Cycle block1 -> block2 -> block1 from the spec example: E301 text as in the spec, on the inst y line, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
