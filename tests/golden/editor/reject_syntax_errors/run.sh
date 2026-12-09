#!/bin/sh
# Синтаксические ошибки: документ не открыт, в панели все ошибки E1xx с номерами строк.
. "$(dirname "$0")/../common.sh"
editor input.net open
echo "exit code: $?"
