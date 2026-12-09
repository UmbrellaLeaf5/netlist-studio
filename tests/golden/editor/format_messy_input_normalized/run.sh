#!/bin/sh
# Табуляции, комментарии и любой порядок строк: после сохранения текст по п. 2.3.
. "$(dirname "$0")/../common.sh"
editor input.net open save net
echo "exit code: $?"
