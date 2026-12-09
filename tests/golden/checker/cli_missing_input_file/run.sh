#!/bin/sh
# Входного файла нет: сообщение с именем файла и причиной по-русски (одинаково в Linux и Windows), код 3.
. "$(dirname "$0")/../common.sh"
checker missing.net
echo "exit code: $?"
