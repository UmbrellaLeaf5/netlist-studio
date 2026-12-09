#!/bin/sh
# Корневой блок называется other и задан --top other: ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker --top other input.net
echo "exit code: $?"
