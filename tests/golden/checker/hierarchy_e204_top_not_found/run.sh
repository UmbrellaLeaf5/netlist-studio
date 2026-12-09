#!/bin/sh
# --top с именем несуществующего блока: E204 с этим именем, код 1.
. "$(dirname "$0")/../common.sh"
checker --top mian input.net
echo "exit code: $?"
