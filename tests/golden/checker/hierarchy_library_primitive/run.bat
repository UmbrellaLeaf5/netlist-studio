@echo off
rem Primitive R is declared only in the library given with -p lib.net: no errors, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% -p lib.net input.net
echo exit code: %ERRORLEVEL%
