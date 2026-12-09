"""Точка входа редактора в собранной версии (netlist-editor).

PyInstaller запускает этот файл как ``__main__`` вне пакета, поэтому
относительный импорт из ``src/editor/__main__.py`` здесь не работает.
Импорт абсолютный; корень репозитория добавляет в пути spec-файл.
"""

from src.editor.main_window import main

if __name__ == "__main__":
    raise SystemExit(main())
