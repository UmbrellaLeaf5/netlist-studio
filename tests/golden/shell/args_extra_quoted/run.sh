#!/bin/sh
# Доп. аргументы разбираются по правилам shlex: путь с пробелом в кавычках — один аргумент, кавычки снимаются.
. "$(dirname "$0")/../common.sh"
shell args state.json
echo "exit code: $?"
