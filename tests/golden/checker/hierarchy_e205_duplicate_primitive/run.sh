#!/bin/sh
# Примитив R объявлен дважды: E205 на втором объявлении, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
