#!/bin/sh
# E501: внешний пин y блока main записан как «pin y -»; ждём одну E501, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net -c pin
echo "exit code: $?"
