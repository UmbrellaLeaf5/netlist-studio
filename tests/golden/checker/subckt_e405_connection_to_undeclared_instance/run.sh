#!/bin/sh
# E405: строка g2.a ссылается на необъявленный инстанс g2; ждём на ней E405, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
