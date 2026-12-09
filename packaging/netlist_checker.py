"""Точка входа чекера в собранной версии (netlist-checker).

PyInstaller запускает этот файл как ``__main__`` вне пакета, поэтому
относительный импорт из ``src/checker/__main__.py`` здесь не работает.
Импорт абсолютный; корень репозитория добавляет в пути spec-файл.
"""

from src.checker.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
