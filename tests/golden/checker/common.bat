rem Common settings for checker golden tests. Called from run.bat of a test
rem after "cd /d %~dp0": makes package src importable and sets CHECKER to
rem the built checker or to "python -m src.checker".
set "PYTHONPATH=%~dp0..\..\.."
set "PYTHONIOENCODING=utf-8"
if not defined PYTHON set "PYTHON=python"
rem A built checker path may contain spaces: drop any quotes, then quote it.
if defined CHECKER set CHECKER="%CHECKER:"=%"
if not defined CHECKER set CHECKER="%PYTHON%" -m src.checker
if not defined GOLDEN_TMP set "GOLDEN_TMP=%TEMP%"
