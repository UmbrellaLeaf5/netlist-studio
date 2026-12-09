#!/bin/sh
# Цепь n3 есть только в строке rr.p, а инстанса rr нет. Строка считается подключением: ждём W604 с пином rr.p, а не E603;
# саму строку отмечает E405 (subckt), E601 нет, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
