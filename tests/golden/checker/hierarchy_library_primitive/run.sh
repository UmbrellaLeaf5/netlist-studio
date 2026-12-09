#!/bin/sh
# Примитив R объявлен только в библиотеке -p lib.net: ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker -p lib.net input.net
echo "exit code: $?"
