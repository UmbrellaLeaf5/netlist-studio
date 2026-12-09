@echo off
rem Plural forms in the summary line: 1, 2, 5, 11, 21 and 22 errors and as many warnings, exit code 1.
rem input.net has 22 pairs of lines "net wK" (W604) and "net eK" (E603); --max-errors N keeps the first N pairs.
setlocal
cd /d "%~dp0"
call ..\common.bat
%CHECKER% input.net -q --max-errors 1
%CHECKER% input.net -q --max-errors 2
%CHECKER% input.net -q --max-errors 5
%CHECKER% input.net -q --max-errors 11
%CHECKER% input.net -q --max-errors 21
%CHECKER% input.net -q
echo exit code: %ERRORLEVEL%
