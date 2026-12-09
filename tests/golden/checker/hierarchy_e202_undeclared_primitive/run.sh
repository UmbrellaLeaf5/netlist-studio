#!/bin/sh
# Инстанс r1 ссылается на необъявленный примитив RES: одна ошибка E202, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
