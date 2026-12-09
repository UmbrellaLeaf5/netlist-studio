#!/bin/sh
# В имени цепи кириллическая с вместо латинской c: одна ошибка E108, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
