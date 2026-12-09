#!/bin/sh
# --max-errors 2: из трёх E603 выводятся первые две, «Итого: 2 ошибки», код 1. Сначала прогон без ограничения.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
checker input.net --max-errors 2
echo "exit code: $?"
