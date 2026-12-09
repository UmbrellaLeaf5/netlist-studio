#!/bin/sh
# Блок main последним в файле (п. 1.2) всё равно корневой: нет ни E204, ни W206 для block1, код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
