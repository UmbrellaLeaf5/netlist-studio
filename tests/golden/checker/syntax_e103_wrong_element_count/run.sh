#!/bin/sh
# Строка net с двумя именами: одна ошибка E103, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
