#!/bin/sh
# Строка wire не относится ни к одному типу строк п. 1.2: одна ошибка E101, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
