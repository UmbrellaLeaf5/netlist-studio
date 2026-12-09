#!/bin/sh
# Одиночный CR не конец строки (п. 1.1): строка 2 с CR — ошибка E101.
. "$(dirname "$0")/../common.sh"
editor input.net open
echo "exit code: $?"
