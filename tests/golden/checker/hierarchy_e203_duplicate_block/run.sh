#!/bin/sh
# Блок leaf определён дважды: E203 на втором определении, код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
