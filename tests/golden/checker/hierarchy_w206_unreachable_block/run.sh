#!/bin/sh
# Блок spare не используется из main: предупреждение W206, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
