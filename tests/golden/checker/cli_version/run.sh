#!/bin/sh
# --version: имя собранной программы netlist-checker и версия при любом способе запуска, код 0.
. "$(dirname "$0")/../common.sh"
checker --version
echo "exit code: $?"
