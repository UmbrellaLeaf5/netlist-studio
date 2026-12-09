@echo off
rem A bad block name gives one E102 on the block line, no E104 inside and no E106 on end, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
