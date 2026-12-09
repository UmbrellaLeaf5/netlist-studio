# Общие настройки командных файлов эталонных тестов оболочки.
# Подключается из run.sh теста: . ../common.sh
# Переходит в папку теста, делает импортируемыми пакеты src и tests и
# объявляет функцию shell: драйвер python -m tests.golden.shell.driver.
# Оболочка — программа с окном, поэтому тест вызывает не её, а драйвер:
# он открывает настоящее окно оболочки без экрана и нажимает кнопки.
# Настройки пишутся только во временную папку, даже при ручном запуске.
cd "$(dirname "$0")" || exit 1
ROOT=$(cd ../../../.. && pwd)
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONIOENCODING=utf-8
export QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-offscreen}
GOLDEN_TMP=${GOLDEN_TMP:-$(mktemp -d)}
export XDG_CONFIG_HOME="$GOLDEN_TMP/config"

shell() {
    "${PYTHON:-python3}" -m tests.golden.shell.driver "$@"
}
