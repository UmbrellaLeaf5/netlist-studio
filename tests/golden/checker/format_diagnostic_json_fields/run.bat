@echo off
rem The JSON report holds Diagnostic.to_dict() in full: all seven fields, exit code 1.
rem severity is a string, loc is a nested object, a missing block is null, not omitted.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net --format json
echo exit code: %ERRORLEVEL%
