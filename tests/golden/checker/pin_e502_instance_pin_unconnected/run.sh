#!/bin/sh
# E502: пин инстанса-примитива «g1.b -»; ждём одну E502 без W504 (не подсхема), код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin
echo "exit code: $?"
