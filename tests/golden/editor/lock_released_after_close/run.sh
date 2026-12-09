#!/bin/sh
# Открытый файл заблокирован (п. 1.8), после закрытия окна блокировки нет.
. "$(dirname "$0")/../common.sh"
editor input.net open lock close lock files
echo "exit code: $?"
