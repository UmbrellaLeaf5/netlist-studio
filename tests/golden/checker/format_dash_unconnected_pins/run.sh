#!/bin/sh
# '-' вместо цепи — пин явно не подключён (п. 1.1): E501 у pin a2, E502 у r1.b, а не E601/E102 для цепи '-', код 1.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
