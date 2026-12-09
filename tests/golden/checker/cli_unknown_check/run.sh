#!/bin/sh
# Неизвестная проверка в --checks (nets вместо net): сообщение со списком допустимых проверок, код 2.
. "$(dirname "$0")/../common.sh"
checker input.net --checks pin,nets
echo "exit code: $?"
