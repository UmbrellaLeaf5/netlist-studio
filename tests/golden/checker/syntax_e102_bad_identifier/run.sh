#!/bin/sh
# Имя цепи n-3 не подходит под [A-Za-z_][A-Za-z0-9_]*: одна ошибка E102, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
