#!/bin/sh
# --no-warnings: W604 не выводится и не считается в «Итого», остаётся E603, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net --no-warnings
echo "exit code: $?"
