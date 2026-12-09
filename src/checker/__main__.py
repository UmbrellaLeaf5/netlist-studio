"""Запуск чекера командой ``python -m src.checker``.

Файл годится и как точка входа PyInstaller (собранный `netlist-checker`).
Там он выполняется как скрипт, без пакета, поэтому импорт абсолютный.
"""

from src.checker.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
