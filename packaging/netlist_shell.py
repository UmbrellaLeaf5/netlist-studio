"""Точка входа оболочки в собранной версии (netlist-shell).

PyInstaller запускает этот файл как ``__main__`` вне пакета, поэтому
относительный импорт из ``src/shell/__main__.py`` здесь не работает.
Импорт абсолютный; корень репозитория добавляет в пути spec-файл.
"""

from src.shell.main_window import main

if __name__ == "__main__":
    raise SystemExit(main())
