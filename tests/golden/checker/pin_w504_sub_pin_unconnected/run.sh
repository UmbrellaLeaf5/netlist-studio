#!/bin/sh
# W504: «u1.b -», а в gate пин b подключён к n2; ждём E502 и сразу за ней W504, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin
echo "exit code: $?"
