"""Список пакетов из pyproject.toml для установки через pip.

Нужен командным файлам build.sh, build.bat, test.sh и test.bat, когда uv
не установлен: тогда окружение создаётся через ``python -m venv``, а пакеты
ставятся через pip. Версии берутся из pyproject.toml, чтобы не повторять
их в каждом командном файле. В отличие от ``uv sync --locked``, pip не
читает uv.lock и ставит последние версии, подходящие под ограничения.

Запуск из корня репозитория:

    python packaging/requirements.py dev build > requirements.txt

Печатает зависимости проекта и перечисленных групп ([dependency-groups]),
по одной на строку. Неизвестная группа — ошибка, код выхода 2.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10: tomllib появился в 3.11
    sys.exit("packaging/requirements.py: нужен Python 3.11 или новее.")

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def requirements(groups: list[str]) -> list[str]:
    """Зависимости проекта и групп groups без повторов, в порядке файла."""
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    known = data.get("dependency-groups", {})
    result = list(data["project"]["dependencies"])
    for group in groups:
        if group not in known:
            raise KeyError(group)
        result += known[group]
    return list(dict.fromkeys(result))


def main(argv: list[str]) -> int:
    try:
        lines = requirements(argv)
    except KeyError as error:
        print(f"packaging/requirements.py: нет группы зависимостей {error}",
              file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
