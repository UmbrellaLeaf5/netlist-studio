@echo off
rem Block main last in the file is still the root: no E204 and no W206 for block1, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
