"""Запуск оболочки: ``python main.py``, то же, что ``python -m src.shell``.

Python добавляет в sys.path папку этого файла, поэтому запуск работает
и не из корня репозитория: ``cd /tmp && python /путь/main.py``. Редактор
и чекер оболочка находит сама (Settings, ProcessRunner).
Автор: К. Транович.
"""

from src.shell.main_window import main

if __name__ == "__main__":
    raise SystemExit(main())
