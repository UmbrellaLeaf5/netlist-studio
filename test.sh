#!/bin/sh
# Прогон всех тестов Netlist Studio в Linux, без сборки (её делает build.sh):
#   1. окружение с группой dev: uv sync --locked, а без uv — venv и pip;
#   2. все тесты через python -m pytest: юнит-тесты (tests/core, tests/checker,
#      tests/editor, tests/shell) и эталонные тесты командной строки
#      (tests/golden).
#
# Запуск из любой папки:  sh test.sh [параметры pytest]
#
# Переменные окружения:
#   UV_PROJECT_ENVIRONMENT  папка виртуального окружения, по умолчанию .venv
#                           в корне репозитория; ту же переменную читает uv
#   PYTHON                  интерпретатор, которым создаётся окружение без uv,
#                           по умолчанию python3 (нужен Python 3.11+)
#   QT_QPA_PLATFORM         по умолчанию offscreen: тесты не открывают окон
#
# При первой ошибке скрипт останавливается с ненулевым кодом выхода.
set -eu
cd "$(dirname "$0")"

VENV=${UV_PROJECT_ENVIRONMENT:-.venv}
PY=$VENV/bin/python

echo "== 1. Окружение: $VENV"
if command -v uv >/dev/null 2>&1; then
    # --inexact не удаляет пакеты группы build, если их поставил build.sh.
    uv sync --locked --inexact --group dev
else
    [ -x "$PY" ] || "${PYTHON:-python3}" -m venv "$VENV"
    "$PY" packaging/requirements.py dev > "$VENV/requirements.txt"
    "$PY" -m pip install --quiet -r "$VENV/requirements.txt"
fi

echo "== 2. Тесты"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"
"$PY" -m pytest "$@"
