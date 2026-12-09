#!/bin/sh
# Сборка Netlist Studio в Linux:
#   1. окружение с группами dev и build: uv sync --locked, а без uv — venv и pip;
#   2. все тесты через python -m pytest: юнит-тесты и эталонные (tests/golden);
#   3. сборка PyInstaller по packaging/netlist-studio.spec: папка
#      dist/netlist-studio/ с программами netlist-shell, netlist-editor,
#      netlist-checker и общей папкой зависимостей _internal/;
#   4. эталонные тесты чекера на собранном файле netlist-checker.
#
# Запуск из любой папки:  sh build.sh
#
# Переменные окружения те же, что у test.sh: UV_PROJECT_ENVIRONMENT (папка
# окружения, по умолчанию .venv), PYTHON (интерпретатор для venv без uv),
# QT_QPA_PLATFORM (по умолчанию offscreen).
#
# При первой ошибке скрипт останавливается с ненулевым кодом выхода.
set -eu
cd "$(dirname "$0")"

VENV=${UV_PROJECT_ENVIRONMENT:-.venv}
PY=$VENV/bin/python

echo "== 1. Окружение: $VENV"
if command -v uv >/dev/null 2>&1; then
    uv sync --locked --group dev --group build
else
    [ -x "$PY" ] || "${PYTHON:-python3}" -m venv "$VENV"
    "$PY" packaging/requirements.py dev build > "$VENV/requirements.txt"
    "$PY" -m pip install --quiet -r "$VENV/requirements.txt"
fi

echo "== 2. Тесты"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"
"$PY" -m pytest -q

echo "== 3. Сборка: dist/netlist-studio/"
"$PY" -m PyInstaller --noconfirm --clean --log-level WARN packaging/netlist-studio.spec

echo "== 4. Эталонные тесты собранного чекера"
"$PY" tests/golden/run_golden.py --checker dist/netlist-studio/netlist-checker checker/

echo "Готово: dist/netlist-studio/"
