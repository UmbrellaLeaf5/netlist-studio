#!/bin/sh
# E503: пин a дважды в строке primitive; ждём на ней E503 с обеими позициями, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin
echo "exit code: $?"
