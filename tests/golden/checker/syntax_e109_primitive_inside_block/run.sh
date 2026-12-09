#!/bin/sh
# Строка primitive внутри блока: одна ошибка E109, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
