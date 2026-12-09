#!/bin/sh
# Лишний end после закрытого блока: одна ошибка E106, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
