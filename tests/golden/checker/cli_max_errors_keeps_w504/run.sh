#!/bin/sh
# --max-errors 1: остаётся E502 и W504 на той же строке, оно уточняет E502 и в лимит не входит; код 1.
. "$(dirname "$0")/../common.sh"
checker input.net --max-errors 1
echo "exit code: $?"
