@echo off
rem --list-codes: codes of all checks ordered by number as in section 7 (W202 next to E202), exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% --list-codes
echo exit code: %ERRORLEVEL%
