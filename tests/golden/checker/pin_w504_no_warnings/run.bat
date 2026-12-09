@echo off
rem W504 with --no-warnings: warning is hidden, E502 stays, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c pin --no-warnings
echo exit code: %ERRORLEVEL%
