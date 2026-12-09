#!/bin/sh
# E601: цепь n2 не объявлена, а на неё ссылаются pin b и r1.q; ждём E601 на каждой из двух строк, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
