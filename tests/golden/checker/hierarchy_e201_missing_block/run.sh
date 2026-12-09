#!/bin/sh
# Инстанс c1 в блоке leaf ссылается на несуществующий блок cell: одна ошибка E201 с именем инстанса, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
