rem Common settings for shell golden tests. Called from run.bat of a test
rem after "cd /d %~dp0": makes packages src and tests importable and sets
rem SHELL_DRIVER to "python -m tests.golden.shell.driver". The shell is
rem a GUI program, so a test runs the driver: it opens the real shell
rem window off screen and presses its buttons. Settings go to GOLDEN_TMP.
set "PYTHONPATH=%~dp0..\..\.."
set "PYTHONIOENCODING=utf-8"
if not defined QT_QPA_PLATFORM set "QT_QPA_PLATFORM=offscreen"
if not defined PYTHON set "PYTHON=python"
set SHELL_DRIVER="%PYTHON%" -m tests.golden.shell.driver
if not defined GOLDEN_TMP set "GOLDEN_TMP=%TEMP%"
