rem Common settings for editor golden tests. Called from run.bat of a test
rem after "cd /d %~dp0": makes packages src and tests importable and sets
rem EDITOR_DRIVER to "python -m tests.golden.editor.driver". The editor is
rem a GUI program, so a test runs the driver: it opens the real editor
rem window off screen and performs user actions (see the driver --help).
set "PYTHONPATH=%~dp0..\..\.."
set "PYTHONIOENCODING=utf-8"
if not defined QT_QPA_PLATFORM set "QT_QPA_PLATFORM=offscreen"
if not defined PYTHON set "PYTHON=python"
set EDITOR_DRIVER="%PYTHON%" -m tests.golden.editor.driver
