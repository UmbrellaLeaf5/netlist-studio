#!/bin/sh
# E503: пин a дважды в primitive библиотеки -p; ждём E503 на строке lib.net, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin -p lib.net
echo "exit code: $?"
