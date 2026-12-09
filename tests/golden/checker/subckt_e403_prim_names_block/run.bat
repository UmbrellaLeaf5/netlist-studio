@echo off
rem E403: instance u1 is prim, but gate is a block; exit code 1.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c subckt
echo exit code: %ERRORLEVEL%
