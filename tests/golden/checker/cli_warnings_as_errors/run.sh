#!/bin/sh
# -W: в файле только предупреждение W604. Без -W код 0, с -W вывод тот же, а код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
checker input.net -W
echo "exit code: $?"
