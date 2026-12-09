#!/bin/sh
# Табуляции и лишние пробелы между элементами, в отступах и в конце строк (п. 1.1): ошибок нет, код 0.
# В input.net они не видны глазом: cat -A input.net показывает табуляцию как ^I.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
