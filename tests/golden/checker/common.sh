# Общие настройки командных файлов эталонных тестов чекера.
# Подключается из run.sh теста: . ../common.sh
# Переходит в папку теста, делает импортируемым пакет src и объявляет
# функцию checker: собранный чекер из $CHECKER или python -m src.checker.
cd "$(dirname "$0")" || exit 1
ROOT=$(cd ../../../.. && pwd)
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONIOENCODING=utf-8
GOLDEN_TMP=${GOLDEN_TMP:-$(mktemp -d)}

checker() {
    if [ -n "$CHECKER" ]; then
        "$CHECKER" "$@"
    else
        "${PYTHON:-python3}" -m src.checker "$@"
    fi
}
