#!/bin/sh
# W504 с -W: вывод тот же, код 1 (W504 всегда идёт вместе с E502, код 1 и без -W).
. "$(dirname "$0")/../common.sh"
checker input.net -c pin -W
echo "exit code: $?"
