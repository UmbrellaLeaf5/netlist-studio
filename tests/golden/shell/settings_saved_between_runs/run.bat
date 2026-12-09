@echo off
rem Dialog settings saved by one shell run are shown by the next run (two processes, one ini).
setlocal
cd /d "%~dp0"
call ..\common.bat
%SHELL_DRIVER% fill "%GOLDEN_TMP%\shell.ini" state.json
echo exit code: %ERRORLEVEL%
%SHELL_DRIVER% show "%GOLDEN_TMP%\shell.ini"
echo exit code: %ERRORLEVEL%
