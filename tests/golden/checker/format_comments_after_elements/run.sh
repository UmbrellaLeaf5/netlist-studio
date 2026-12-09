#!/bin/sh
# Комментарий после элементов строки любого типа (п. 1.1) не читается: ошибок нет, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
