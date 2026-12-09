#!/bin/sh
# С --lenient-primitives необъявленный примитив RES — предупреждение W202, код 0.
. "$(dirname "$0")/../common.sh"
checker --lenient-primitives input.net
echo "exit code: $?"
