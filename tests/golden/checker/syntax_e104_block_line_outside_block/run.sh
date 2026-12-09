#!/bin/sh
# Строка net до первого блока: одна ошибка E104, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
