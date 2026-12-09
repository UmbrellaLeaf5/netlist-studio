@echo off
rem Block leaf unclosed at the end of file gives E105 but is still parsed: no E201, E501 inside it, exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net
echo exit code: %ERRORLEVEL%
