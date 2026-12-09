@echo off
rem Forgotten end: block leaf inside unclosed block main gives E105 on the block leaf line, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
