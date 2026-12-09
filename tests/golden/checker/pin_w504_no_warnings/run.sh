#!/bin/sh
# W504 с --no-warnings: предупреждение скрыто, остаётся одна E502, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin --no-warnings
echo "exit code: $?"
