#!/bin/sh
# Повторное определение leaf (E203) тоже проверяется: его инстанс на несуществующий блок даёт E201; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
