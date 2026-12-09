@echo off
rem -W: the file has warning W604 only. Without -W exit code 0, with -W the same output and exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
%CHECKER% input.net -W
echo exit code: %ERRORLEVEL%
