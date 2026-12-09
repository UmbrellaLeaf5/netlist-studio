#!/bin/sh
# E602: «net n1» повторена; ждём одну E602 на повторной строке с номерами обеих строк, без E603 и W604 для n1, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
