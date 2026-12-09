#!/bin/sh
# В файле нет блока main: одна ошибка E204 без номера строки, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
