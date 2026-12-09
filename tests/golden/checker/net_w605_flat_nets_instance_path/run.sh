#!/bin/sh
# W605: цепь w блока leaf висит в экземпляре main/u/x. Без --flat-nets W605 нет; с флагом ждём одно W605 на строке
# «inst x» с путём main/u/x (у y пины подключены), код 0. Только -c net: «x.a -» и «x.b -» дают ещё E502 и W504 в PinCheck.
. "$(dirname "$0")/../common.sh"
checker input.net -c net
echo "exit code: $?"
checker input.net -c net --flat-nets
echo "exit code: $?"
