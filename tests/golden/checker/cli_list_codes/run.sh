#!/bin/sh
# --list-codes: таблица кодов всех проверок по номеру, как в разделе 7 (W202 рядом с E202), код 0.
. "$(dirname "$0")/../common.sh"
checker --list-codes
echo "exit code: $?"
