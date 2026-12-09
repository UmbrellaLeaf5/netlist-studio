#!/bin/sh
# E404: имя инстанса g1 повторено; ждём E404 на втором inst со ссылкой на первый, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
