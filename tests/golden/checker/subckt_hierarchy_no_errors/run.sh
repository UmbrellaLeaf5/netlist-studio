#!/bin/sh
# Все проверки: иерархия, где пины инстансов совпадают с определениями; ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
