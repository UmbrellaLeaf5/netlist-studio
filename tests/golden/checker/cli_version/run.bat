@echo off
rem --version: the name of the built program netlist-checker and the version, whatever the launch, exit code 0.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% --version
echo exit code: %ERRORLEVEL%
