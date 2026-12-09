#!/bin/sh
# Диагностики четырёх проверок идут по номеру строки, а не по порядку проверок (syntax, hierarchy, pin, net), код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
