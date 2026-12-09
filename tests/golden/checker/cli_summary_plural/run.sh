#!/bin/sh
# Склонение в «Итого» (п. 6.3): 1 ошибка, 2 ошибки, 5 ошибок, 11 ошибок, 21 ошибка, 22 ошибки, так же предупреждения.
# В input.net 22 пары строк «net wK» (W604) и «net eK» (E603); --max-errors N оставляет первые N пар. Код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -q --max-errors 1
checker input.net -q --max-errors 2
checker input.net -q --max-errors 5
checker input.net -q --max-errors 11
checker input.net -q --max-errors 21
checker input.net -q
echo "exit code: $?"
