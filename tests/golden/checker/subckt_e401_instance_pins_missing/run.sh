#!/bin/sh
# E401: у u1 упомянут только пин a; ждём по E401 на пины b и y на строке inst, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c subckt
echo "exit code: $?"
