#!/bin/sh
# Нет библиотеки примитивов -p: сообщение с именем библиотеки, а не входного файла, код 3.
. "$(dirname "$0")/../common.sh"
checker input.net -p missing.lib
echo "exit code: $?"
