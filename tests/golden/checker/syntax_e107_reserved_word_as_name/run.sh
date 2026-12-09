#!/bin/sh
# Цепь с именем prim: зарезервированное слово вместо идентификатора, одна ошибка E107, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
