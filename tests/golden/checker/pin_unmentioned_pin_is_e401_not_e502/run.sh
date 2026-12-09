#!/bin/sh
# Все проверки: пин g1.b не упомянут вовсе; это E401 (subckt), а не E502, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
