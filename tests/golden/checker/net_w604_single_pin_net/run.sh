#!/bin/sh
# W604: цепь tap подключена только к пину r1.q; ждём W604 на строке «net tap», это предупреждение, поэтому код 0.
. "$(dirname "$0")/../common.sh"
checker input.net
echo "exit code: $?"
