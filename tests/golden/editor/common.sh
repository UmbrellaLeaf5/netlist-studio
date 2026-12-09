# Общие настройки командных файлов эталонных тестов редактора.
# Подключается из run.sh теста: . ../common.sh
# Переходит в папку теста, делает импортируемыми пакеты src и tests и
# объявляет функцию editor: драйвер python -m tests.golden.editor.driver.
# Редактор — программа с окном, поэтому тест вызывает не его, а драйвер:
# он открывает настоящее окно редактора без экрана и выполняет действия
# пользователя (список: editor --help).
cd "$(dirname "$0")" || exit 1
ROOT=$(cd ../../../.. && pwd)
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONIOENCODING=utf-8
export QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-offscreen}
# Настройки пользователя (~/.config/Netlist) тест не трогает даже при ручном запуске.
GOLDEN_TMP=${GOLDEN_TMP:-$(mktemp -d)}
export XDG_CONFIG_HOME="$GOLDEN_TMP/config"

editor() {
    "${PYTHON:-python3}" -m tests.golden.editor.driver "$@"
}
