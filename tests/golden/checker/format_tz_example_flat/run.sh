#!/bin/sh
# Пример 1 из ТЗ (плоский нетлист) в формате п. 1.5: ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
