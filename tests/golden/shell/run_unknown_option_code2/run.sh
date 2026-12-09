#!/bin/sh
# Неизвестная опция в доп. аргументах: argparse чекера отказывает, код 2, итог «Ошибка запуска: неверные аргументы».
. "$(dirname "$0")/../common.sh"
shell run state.json
echo "exit code: $?"
