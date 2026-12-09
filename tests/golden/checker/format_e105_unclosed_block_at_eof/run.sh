#!/bin/sh
# Незакрытый в конце файла блок leaf даёт E105, но попадает в разбор (п. 2.2): нет E201, есть E501 внутри него, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
