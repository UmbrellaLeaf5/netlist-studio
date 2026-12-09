#!/bin/sh
# Пример 2 из п. 1.5 дословно: русский комментарий в строке 1 по п. 1.1 даёт E108, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
