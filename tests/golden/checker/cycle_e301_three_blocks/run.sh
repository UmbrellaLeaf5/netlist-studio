#!/bin/sh
# Цикл из трёх блоков a -> b -> c -> a: одна E301 со всем путём, ошибка на строке inst, которая замыкает цикл; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
