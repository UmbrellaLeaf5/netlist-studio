@echo off
rem The file ends without end: E105 is on the block main line, main is still parsed (no E204), exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
