#!/bin/sh
# Забытый end: block leaf внутри незакрытого main даёт E105 на строке block leaf, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
