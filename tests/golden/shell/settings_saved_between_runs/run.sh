#!/bin/sh
# Требование ТЗ, разд. 4: форма, заполненная и закрытая в одном запуске оболочки, открывается такой же в следующем (два процесса, один ini).
. "$(dirname "$0")/../common.sh"
shell fill "$GOLDEN_TMP/shell.ini" state.json
echo "exit code: $?"
shell show "$GOLDEN_TMP/shell.ini"
echo "exit code: $?"
