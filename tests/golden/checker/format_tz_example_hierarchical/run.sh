#!/bin/sh
# Пример 2 из ТЗ (иерархический нетлист) в формате п. 1.5: ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
