#!/bin/sh
# Неизвестная опция --strict: usage и сообщение argparse в stderr, файл не проверяется, код 2.
. "$(dirname "$0")/../common.sh"
checker input.net --strict
echo "exit code: $?"
