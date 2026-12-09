#!/bin/sh
# Файл кончился без end: E105 стоит на строке block main, а не в конце; main разобран, E204 нет; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
