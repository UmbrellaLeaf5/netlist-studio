@echo off
rem CRLF line ends are read like LF: no E101 for CR, the only E501 is on line 5, exit code 1.
rem The input is written to GOLDEN_TMP: git may turn CRLF of a committed file into LF.
rem echo in cmd ends every line with CRLF.
setlocal
cd /d "%~dp0"
call ..\common.bat
(
echo # CRLF line endings
echo primitive res a b
echo block main
echo pin a1 n1
echo pin a2 -
echo net n1
echo inst r1 prim res
echo r1.a n1
echo r1.b n1
echo end
) > "%GOLDEN_TMP%\crlf.net"
cd /d "%GOLDEN_TMP%"
%CHECKER% crlf.net
echo exit code: %ERRORLEVEL%
