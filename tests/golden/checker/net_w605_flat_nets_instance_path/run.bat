@echo off
rem W605: net w of block leaf floats in instance main/u/x. No W605 without --flat-nets; with the flag one W605 on line
rem "inst x" with path main/u/x (pins of y are connected), exit code 0. Only -c net: x.a and x.b also give E502 and W504.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -c net
echo exit code: %ERRORLEVEL%
%CHECKER% input.net -c net --flat-nets
echo exit code: %ERRORLEVEL%
