#!/bin/sh
# E503: «pin a» повторён в блоке; ждём E503 на повторе с номерами обеих строк, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin
echo "exit code: $?"
