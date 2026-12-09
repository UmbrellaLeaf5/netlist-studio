#!/bin/sh
# -q: вместо отчёта только строка «Итого: 1 ошибка, 1 предупреждение», код 1 как и без -q.
. "$(dirname "$0")/../common.sh"
checker input.net -q
echo "exit code: $?"
