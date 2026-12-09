@echo off
rem -o FILE: the report goes to the file, stdout is empty (nothing before "exit code"), exit code 1; then print the file.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -o "%GOLDEN_TMP%\report.txt"
echo exit code: %ERRORLEVEL%
echo --- report.txt
type "%GOLDEN_TMP%\report.txt"
