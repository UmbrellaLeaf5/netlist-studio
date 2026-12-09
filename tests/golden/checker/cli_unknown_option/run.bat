@echo off
rem Unknown option --strict: usage and the argparse message on stderr, the file is not checked, exit code 2.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --strict
echo exit code: %ERRORLEVEL%
