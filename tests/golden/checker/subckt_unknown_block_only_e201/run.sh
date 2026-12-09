#!/bin/sh
# Все проверки: инстанс несуществующего блока даёт только E201, без E40x; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
