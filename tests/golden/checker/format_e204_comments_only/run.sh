#!/bin/sh
# Файл только из комментариев и пустых строк читается как пустой: единственная ошибка — E204, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
