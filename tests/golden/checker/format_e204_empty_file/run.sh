#!/bin/sh
# Пустой файл (0 байт) синтаксически верен: единственная ошибка — E204, блока main нет, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
