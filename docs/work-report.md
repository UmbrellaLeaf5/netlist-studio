# Финальная сборка, тестирование и отладка: описание работы по модулям

Этап включал три шага, выполненных для всех модулей:

1. Окончательная сборка трёх программ: оболочки, редактора и чекера.
2. Эталонные тесты для автоматического прогона в сборке: входные файлы, командные файлы
   `run.sh`/`run.bat` и эталонный вывод `expected.out` (устройство описано в
   [tests/golden/README.md](../tests/golden/README.md)).
3. Прогон тестов и финальная отладка.

Код в каждом модуле написан в стиле его автора (авторы по разделу 9
[interfaces.md](interfaces.md)). Номера строк ниже указаны **по текущей версии файлов**, то есть
после изменений. Сравнение шло с коммитом `b253dd2`.

## Итоговые результаты

| Что | Результат (Linux, Python 3.12) |
| --- | --- |
| Юнит-тесты и эталонные тесты (`pytest`) | 589 passed, 262 subtests passed (до этапа было 519) |
| Эталонные тесты (`tests/golden/run_golden.py`) | 110 тестов: чекер 83, редактор 17, оболочка 10; расхождений 0 |
| Сборка `sh build.sh` | код 0; `dist/netlist-studio/` (около 175 МБ) |
| Эталонные тесты чекера на собранном `netlist-checker` | 83 теста, расхождений 0 |
| Запуск собранных `netlist-shell` и `netlist-editor` | окна работают (остановлены по таймауту) |

Каждый новый тест хотя бы раз был увиден упавшим: на испорченном эталоне или на намеренно
испорченной копии кода.

---

## Л. Сальникова — PinCheck, SubcircuitCheck (чекер)

### Исправленная ошибка

При трёх и более упоминаниях одного пина в строке `primitive` (например, `primitive R a b a a`)
выдавались одинаковые ошибки E503: тот же код, текст и строка. Это нарушало общий контракт
проверок «дубликаты одной ошибки не выдаются».

### `src/checker/pin_check.py`

- **Строки 24–25**, docstring модуля, описание E503. Дописано: «…а вместо двух строк сообщение
  называет две позиции в списке пинов».
- **Строки 122–125**, docstring `_check_primitive_pins`. Было: «в сообщении указан номер повтора
  по порядку, а не вторая строка». Стало: «вместо строк сообщение называет их позиции в списке
  пинов (с 1)…», плюс объяснение, почему без позиций получились бы дубликаты.
- **Строка 127.** `seen: set[str] = set()` заменено на
  `first: dict[str, int] = {}  # имя пина -> позиция первого упоминания`.
- **Строки 129–138**, цикл. Было `for name in prim.pin_names` с проверкой `if name in seen`.
  Стало `for position, name in enumerate(prim.pin_names, 1)`: первое упоминание запоминает
  позицию, повтор даёт E503. К сообщению «пин 'a' примитива 'R' указан в объявлении больше
  одного раза» дописано «(позиция 1 и позиция 3 в списке пинов)».

### `src/checker/subcircuit_check.py`

Без изменений: сверка с п. 4.6, разделом 7 и общим контрактом расхождений не нашла.
Дополнительно обе проверки прогнаны на 30 000 случайных черновиков: исключений, дубликатов и
нарушений порядка нет.

### Тесты

- **`tests/checker/test_salnikova_pin_subcircuit.py`, строки 266–276.** Новый
  `test_30_repeats_in_primitive_are_not_duplicates`: для `Primitive("R", ["A","B","A","A"])`
  должно быть две разные E503 с текстами «позиция 1 и позиция 3» и «позиция 1 и позиция 4».
- **19 эталонных тестов** в `tests/golden/checker/`:

| Папка | Что проверяет |
| --- | --- |
| `subckt_e401_instance_pins_missing` | у инстанса нет двух пинов определения: две E401 |
| `subckt_e402_instance_pin_extra` | лишний пин `g1.c`: E402 |
| `subckt_e403_sub_names_primitive` | `sub` на имя примитива: E403 |
| `subckt_e403_prim_names_block` | `prim` на имя блока: E403 |
| `subckt_e404_instance_name_repeated` | повтор имени инстанса: E404, без ложных E401 |
| `subckt_e405_connection_to_undeclared_instance` | `g2.a` без инстанса `g2`: E405 |
| `subckt_unknown_block_only_e201` | несуществующий блок: только E201, без E40x |
| `subckt_e403_full_run_no_e201` | полный прогон: только E403, без E201 |
| `subckt_hierarchy_no_errors` | двухуровневая иерархия без ошибок, код 0 |
| `pin_e501_block_pin_unconnected` | `pin a -`: E501 |
| `pin_e502_instance_pin_unconnected` | пин примитива `-`: E502 без W504 |
| `pin_e503_block_pin_repeated` | повтор `pin a`: E503 с обеими строками |
| `pin_e503_instance_pin_repeated` | повтор `g1.a`: E503 с обеими строками |
| `pin_e503_primitive_pin_repeated` | повтор пина в `primitive`: E503 с позициями |
| `pin_e503_library_primitive_pin_repeated` | то же в библиотеке `-p lib.net` |
| `pin_w504_sub_pin_unconnected` | пин подсхемы `-`: E502 и W504 |
| `pin_w504_warnings_as_errors` | то же с `-W`, код 1 |
| `pin_w504_no_warnings` | `--no-warnings`: W504 скрыто, E502 осталось |
| `pin_unmentioned_pin_is_e401_not_e502` | неупомянутый пин даёт E401, а не E502 |

---

## Н. Чиркин — ModelUtils, SyntaxCheck, HierarchyCheck (чекер)

### `src/checker/syntax_check.py`

- **Строки 17, 20–21, 24**, словарь `CODES` (его печатает `--list-codes`), приведён к разделу 7:

| Код | Было | Стало |
| --- | --- | --- |
| E101 | «нераспознанная строка» | «нераспознанный тип строки» |
| E104 | «строка блока вне блока» | «строка блока (pin/net/inst/INST.PIN) вне блока» |
| E105 | «вложенный или незакрытый блок» | «block внутри незакрытого блока / блок не закрыт к концу файла» |
| E108 | «недопустимый не-ASCII символ» | «недопустимый (не-ASCII) символ» |

- **Строки 78–121.** Проверки одной строки вынесены во вложенную функцию
  `lexical(number, line, tokens) -> LineKind | None`. Все `continue` внутри неё (строки 84, 87,
  91, 95) заменены на `return None`. Вызов `tokenize(line)` и пропуск пустой строки
  (`LineKind.BLANK`) перенесены в основной цикл.
- **Строки 122–134**, новый основной цикл. Если `lexical` вернул `None`, а строка начинается
  с `block`, блок всё равно считается открытым (`current, opened_at = …`). Раньше
  `block 7main` давал E102, после чего каждая строка блока давала E104, а его `end` — E106.
- **Строки 138, 143, 148, 150.** Условия `current is not None` и `current is None` заменены на
  `opened_at is not None` и `opened_at is None`: блок с неверным именем тоже считается открытым.
- **Строки 153–155.** E105 «блок не закрыт к концу файла» выдаётся, только если на строке
  `block` ещё нет ошибки: `all(d.loc.line != opened_at for d in diags)`.
- **Строки 157–158.** `return diags` заменено на
  `return sorted(diags, key=lambda d: d.loc.line)`: E105 стоял в конце списка, хотя относится
  к строке выше.

### `src/checker/hierarchy_check.py`

- **Строки 19–21, 23–25**, `CODES` приведены к разделу 7:

| Код | Было | Стало |
| --- | --- | --- |
| E201 | «неизвестный блок» | «подсхема ссылается на несуществующий блок (неполнота иерархии)» |
| E202 | «неизвестный примитив» | «примитив не объявлен (не входит в разрешённый набор)» |
| W202 | «неизвестный примитив (предупреждение)» | «примитив не объявлен (при --lenient-primitives)» |
| E204 | «корневой блок не найден» | «нет корневого блока» |
| E205 | «повторное определение примитива» | «повторное объявление примитива» |
| W206 | «недостижимый блок» | «блок недостижим из корневого» |

- **Строка 31.** В сигнатуру `check` добавлен `**kw`, как требует общий контракт раздела 4.
- **Строки 56–62.** Новая вложенная функция `missing_block(...)`: выдаёт E201, только если имени
  нет среди примитивов. Иначе это перепутанный вид, то есть E403 в SubcircuitCheck, а наборы
  ошибок разных проверок не должны пересекаться.
- **Строки 61 и 64**, текст E201. Было «неизвестный блок 'X'». Стало «инстанс 'x1' ссылается на
  несуществующий блок 'block7'», дословно как в примере п. 6.3.
- **Строки 66–68.** Обход повторных определений блока (`enumerate(blocks)`): E201 теперь
  выдаётся и во втором определении. Раньше walker смотрел только первое определение, и такую
  ошибку не сообщал никто.
- **Строки 69–75.** E202/W202 не выдаётся, если `prim` указывает на имя блока (это тоже E403).
  Текст: было «неизвестный примитив 'X'», стало «инстанс 'r1' ссылается на необъявленный
  примитив 'RES'».

### `src/checker/model_utils.py`

Без изменений: расхождений с п. 4.1 нет.

### Тесты

- **`tests/checker/test_syntax_check.py`, строки 65–102**, четыре новых теста:
  - `test_bad_block_line_still_opens_block`;
  - `test_bad_line_does_not_close_block`;
  - `test_unclosed_block_error_is_ordered_by_line`;
  - `test_codes_match_section_7`.
- **`tests/checker/test_hierarchy_check.py`, строки 99–166**, пять новых тестов:
  - `test_missing_block_text_names_instance`;
  - `test_wrong_kind_is_left_to_subcircuit_check`;
  - `test_missing_block_in_repeated_definition`;
  - `test_accepts_other_keywords`;
  - `test_codes_match_section_7`.
- **24 эталонных теста:**
  - `syntax_e101`…`syntax_e109`: по одному на каждый код, а также
    `syntax_e102_bad_block_name_no_cascade`, `syntax_e105_nested_block`,
    `syntax_e105_unclosed_block_at_eof`, `syntax_e108_tz_example_russian_comment` и
    `syntax_several_errors_parsing_continues`;
  - `hierarchy_e201_missing_block`, `hierarchy_e201_in_repeated_definition`,
    `hierarchy_e202_undeclared_primitive`, `hierarchy_w202_lenient_primitives`,
    `hierarchy_library_primitive`, `hierarchy_e203_duplicate_block`, `hierarchy_e204_no_main`,
    `hierarchy_e204_top_not_found`, `hierarchy_e205_duplicate_primitive`,
    `hierarchy_w206_unreachable_block`, `hierarchy_top_other`.

---

## М. Большаков — CycleCheck (чекер)

- **`src/checker/cycle_check.py`, строка 88.** Описание кода: было «Цикл в иерархии блоков», стало
  «цикл в иерархии», как в разделе 7. Только эта строка в `--list-codes` начиналась с заглавной
  буквы. Логика верна: проверена на 3000 случайных иерархиях с настоящим HierarchyWalker.
- **`tests/checker/test_cycle_check.py`, строки 54–57.** Ожидание в `test_metadata` обновлено на
  «цикл в иерархии», добавлен комментарий, зачем текст сравнивается дословно.
- **6 эталонных тестов:**

| Папка | Ожидаемый результат |
| --- | --- |
| `cycle_e301_self_loop` | `main -> u1 (leaf) -> again (leaf)` |
| `cycle_e301_two_blocks` | дословно пример п. 4.5: `main -> b1 (block1) -> x (block2) -> y (block1)` |
| `cycle_e301_three_blocks` | `main -> ua (a) -> ub (b) -> uc (c) -> back (a)` |
| `cycle_e301_two_independent_cycles` | две E301 в порядке блоков |
| `cycle_e301_unreachable_from_main` | путь начинается с минимального по имени блока |
| `cycle_diamond_no_error` | ромб без цикла, код 0 |

---

## М. Шифрин — CheckerParser, NetCheck, CheckerCLI (чекер)

### `src/checker/__main__.py`

- **Строки 1–7.** `from .cli import main` заменено на `from src.checker.cli import main`, в
  docstring дописано, что файл служит точкой входа PyInstaller. С относительным импортом файл
  нельзя было запустить как скрипт (`ImportError: attempted relative import with no known
  parent package`), а собранный чекер запускается именно так.

### `src/checker/cli.py`

- **Строки 8–10, 16**, docstring модуля. Добавлен запуск `netlist-checker FILE [опции]`,
  «сообщение в `err`» заменено на «сообщение с именем файла в `err`».
- **Строки 36–37.** Добавлены `import codecs` и `import errno`.
- **Строки 72–86.**
  - `PROG = "python -m src.checker"` заменено на `PROG = "netlist-checker"`, с комментарием:
    вывод не должен зависеть от способа запуска.
  - Добавлен словарь `_IO_REASONS`: ENOENT → «нет такого файла или каталога», EACCES → «нет
    доступа», EISDIR → «это каталог».
- **Строка 177.** В начало `main()` добавлен вызов `_utf8_output()`.
- **Строки 205–216**, чтение файлов. Переменная `reading` запоминает, какой файл читается.
  Было `{PROG}: ошибка: {exc}` (например, `[Errno 2] No such file or directory`). Стало
  «ошибка: не удалось прочитать файл 'missing.lib': нет такого файла или каталога».
- **Строки 239–241.** Было «не удалось записать отчёт: {exc}». Стало «не удалось записать отчёт
  в файл '…': {причина}».
- **Строки 319–328**, `_codes_table`. Сортировка по номеру кода без буквы (`code[1:]`), как в
  разделе 7: W202 стоит рядом с E202, а W604 — среди кодов `net`, а не в конце таблицы.
- **Строки 332–350**, две новые функции:
  - `_utf8_output()` переводит stdout и stderr в UTF-8. Раньше вывод в канал с кодировкой cp1252
    или cp1251 падал с `UnicodeEncodeError` и кодом 1;
  - `_io_reason(exc)` выбирает причину ошибки для сообщения.
- **Строки 371–376, 380–382**, `_cut_after_errors`. Docstring: было «Обрезать список сразу после
  `limit`-й ошибки». Дописано условие: предупреждение на той же строке, что и последняя
  оставленная ошибка (W504 к E502), сохраняется. Раньше `--max-errors 1` выбрасывал W504.

### `src/checker/net_check.py`

- **Строки 315–316, 320.** Сообщение W605: было «снаружи не подключены пины 'x.a'» при любом числе
  пинов. Стало «снаружи не подключён пин 'x.a'» или «снаружи не подключены пины 'x.a', 'x.b'».

### `src/checker/checker_parser.py`

- **Строки 38 и 40.** Убран импорт `Literal, cast`, добавлен `InstanceKind`.
- **Строка 100.** `kind: Literal["sub", "prim"]` заменено на
  `kind: InstanceKind      # элемент enum, как требует InstanceView`.
- **Строки 233–235.** Комментарий о том, что вид в сырых данных всегда `"sub"` или `"prim"`.
- **Строка 240.** `cast("Literal['sub', 'prim']", inst.kind)` заменено на
  `InstanceKind(inst.kind)`.

### Тесты

- **`tests/checker/test_shifrin_cli.py`, строки 2, 5–7, 116–123, 156–206**, новые тесты:
  - `test_program_name_does_not_depend_on_launch`;
  - `test_report_is_utf8_whatever_the_locale`;
  - `test_io_errors_name_the_file_in_portable_words`;
  - `test_code_table_follows_section_7`;
  - `test_limit_keeps_warning_on_line_of_last_error`.
- **`tests/checker/test_shifrin_net.py`, строки 72–84.** Новый
  `test_flat_nets_message_agrees_with_number_of_pins`.
- **`tests/checker/test_shifrin_parser.py`, строки 10, 62–71.** Новый
  `test_instance_kind_is_enum_member`.
- **23 эталонных теста:**
  - `net_e601_undeclared_net`, `net_e602_net_declared_twice`, `net_e603_unconnected_net`,
    `net_w604_single_pin_net`, `net_w604_orphan_line_only`, `net_w605_flat_nets_instance_path`;
  - `cli_format_json`, `cli_output_file`, `cli_quiet`, `cli_warnings_as_errors`,
    `cli_no_warnings`, `cli_max_errors`, `cli_max_errors_keeps_w504`, `cli_checks_subset`,
    `cli_list_codes`, `cli_version`;
  - `cli_no_arguments` и `cli_unknown_option`, `cli_unknown_check` (код 2);
  - `cli_missing_input_file`, `cli_missing_library` (код 3);
  - `cli_sorted_by_line_across_checks`, `cli_summary_plural` (1, 2, 5, 11, 21, 22 ошибки).

---

## Н. Бучилкин — NetlistParser, NetlistSerializer, HierarchyWalker (ядро)

### `src/core/parser.py`

- **Строки 95 и 148.** `lines = text.splitlines()` заменено на `lines = self._lines(text)` в
  `parse` и `parse_library`.
- **Строки 169–180.** Новый `@staticmethod _lines(text)`: делит текст только по `\n` и отрезает
  `\r` в конце строки (`removesuffix("\r")`). `splitlines()` резал ещё по `\f`, `\v`, `\x85`,
  U+2028 и одиночному CR. Из-за этого сдвигались номера строк, а E108 превращалась в E101 не
  на той строке. По п. 1.1 конец строки — только LF или CRLF.

### `serializer.py`, `hierarchy.py`

Без изменений. Сверка с п. 2.3–2.4: формат вывода совпадает, обход итеративный (проверен на
глубине 1500), на циклах конечен.

### Тесты

- **`tests/core/test_parser.py`, строки 360–382, 507–511**, новые тесты:
  - `test_crlf_lines_reach_syntax_check_without_cr`;
  - `test_only_lf_ends_a_line`;
  - `test_library_lines_split_only_by_lf`.
- **`tests/core/test_serializer.py`, строки 297–302.** Из docstring `RoundTripTest` убрана
  устаревшая фраза «у Netlist нет `__eq__`».
- **`tests/core/test_serializer.py`, строки 366–371.** Новый
  `test_contract_equality_for_model_read_from_its_text` проверяет буквально
  `Netlist.from_view(CheckerDraft(parse(serialize(m)).raw)) == m`.
- **9 эталонных тестов `format_`:**
  - `format_tz_example_hierarchical`;
  - `format_comments_after_elements`;
  - `format_tabs_and_spaces`;
  - `format_crlf_line_endings` (вход с CRLF создаётся командным файлом);
  - `format_e204_empty_file`;
  - `format_e204_comments_only`;
  - `format_main_not_first`;
  - `format_dash_unconnected_pins`;
  - `format_e105_unclosed_block_at_eof`.

  Тест `format_tz_example_flat` создан как образец каркаса и тоже относится к этой группе.

---

## Д. Криворучко — NetlistModel: model, netlist, entities, views, diagnostics, errors (ядро)

**Изменения в исходниках:** нет. Проверено и соответствует п. 2.1 и разделу 0:
- фасад `src.core.model` экспортирует все имена;
- зависимости между модулями — как в разделе 0;
- `Diagnostic.format()` даёт формы `file:line:`, `file:` и `<editor>`;
- `to_dict()` выдаёт 7 полей;
- `Netlist.__eq__` учитывает `SourceLoc`;
- Qt не импортируется.

**Тесты:** эталонный тест `format_diagnostic_json_fields`. В `--format json` выводятся все поля
`Diagnostic.to_dict()`: `block: null` у E205, все поля у E501, `"severity": "warning"` у W604,
а также `errors: 2` и `warnings: 1`.

---

## А. Пронин — Canvas, BlockList, ToolPalette, EditorMainWindow (редактор)

### `src/editor/canvas.py`

- **Строка 15.** Добавлен `import math`.
- **Строка 71.** Новая константа `SIDES = ("left", "right", "top", "bottom")`.
- **Строки 563–647**, четыре новые функции:
  - `_numbers(value, count)`: ровно `count` конечных чисел или `None`;
  - `_clean_pins`: сторона из `SIDES` и числовое смещение;
  - `_clean_net`: только горизонтальные и вертикальные отрезки;
  - `_clean_geometry(data)`: оставляет из геометрии блока в `.sch.json` только верные записи.
- **Строка 1063**, `load_draft`. `str(name): dict(data)` заменено на
  `str(name): _clean_geometry(data)`. Раньше правильный JSON с неверными значениями
  (`"frame": "oops"`, `"pos": [240, "x"]`) ронял открытие с TypeError, ValueError или
  AttributeError, и файл оставался заблокированным. Теперь такие объекты раскладываются
  автоматически, как недостающие (п. 1.6).

### `src/editor/main_window.py`

- **Строки 511–514**, `open_document`. `diagnostics = self.canvas.commit()` заменено на
  `diagnostics = list(result.parse.diagnostics)` плюс `diagnostics += self.canvas.commit()`.
  Прежняя строка `diagnostics = list(result.parse.diagnostics)` ниже удалена. Предупреждения
  проверки иерархии (например, W206) больше не теряются.
- **Строки 903–909**, `closeEvent`. `autosave.flush()` вызывается только при
  `self.fm.current_path is not None`. Раньше при закрытии нового документа без сохранения в stderr
  печаталась трассировка «Дефект автосохранения».

### Тесты

- **`tests/editor/test_canvas.py`, строки 243–267.** Новый
  `test_invalid_schematic_values_are_laid_out_automatically`.
- **`tests/editor/test_main_window.py`, строки 22, 363–397**, новые тесты:
  - `test_close_unsaved_new_document_does_not_flush_autosave`;
  - `test_open_shows_hierarchy_warnings_of_accepted_document`.
- **Драйвер `tests/golden/editor/driver.py`** (542 строки), запуск
  `python -m tests.golden.editor.driver FILE ДЕЙСТВИЕ…`.
  - Поднимает настоящий `EditorMainWindow` без экрана, работает с копией файла во временной
    папке и пишет настройки во временный ini.
  - Отвечает на диалоги и заменяет пути, pid и время метками.
  - Действия: `open`, `save`, `close`, `undo`, `redo`, `add-block`, `add-inst`, `autosave`,
    `answer`, `other-open`, `other-crash`, `edit-outside`, `net`, `files`, `lock`, `history`,
    `layout`.
- **Общие файлы** `tests/golden/editor/common.sh` и `common.bat`.
- **9 эталонных тестов:**
  - `open_tz_example_flat`, `open_tz_example_hier`;
  - `format_messy_input_normalized`;
  - `reject_syntax_errors`, `reject_e301_hierarchy_cycle`, `reject_e201_missing_block`;
  - `roundtrip_reopen_same_text`;
  - `undo_add_undo_redo_save`;
  - `schematic_invalid_values_autolayout`.

---

## Н. Акрамов — FileManager, UndoStack, Autosave (редактор)

### `src/editor/file_manager.py`

- **Строки 116–134.** Новая функция `_access_error(exc)` переносит в `FileAccessError` errno, текст
  и имена файлов (`filename`, `filename2`). Раньше `FileAccessError(*exc.args)` терял имя файла:
  сообщение было `[Errno 2] No such file or directory` без указания, какой файл.
- **Строки 139–141**, docstring `read_text`. Дописано: «Байты декодируются без universal
  newlines: одиночный CR не является концом строки (§ 1.1)».
- **Строка 153.** `Path(path).read_text(encoding="utf-8", errors="replace")` заменено на
  `Path(path).read_bytes().decode("utf-8", errors="replace")`. Раньше файл `block main\rpin a n…`
  давал в чекере W604 вместо E101.
- **Строки 155, 206, 265, 417, 496, 511, 620, 675, 712, 798.** Во всех десяти местах
  `raise FileAccessError(*exc.args) from exc` заменено на `raise _access_error(exc) from exc`.

### `undo_stack.py`, `autosave.py`

Без изменений, сквозной сценарий п. 8 проходит.

### Тесты

- **`tests/editor/test_editor_file_manager.py`, строки 56–62, 70–83**, новые тесты:
  - `test_read_text_keeps_lone_cr_and_crlf_for_syntax_check`;
  - `test_access_errors_keep_errno_and_file_name`.
- **8 эталонных тестов:**

| Папка | Что проверяет |
| --- | --- |
| `lock_held_by_live_editor` | файл держит работающий процесс: открыть нельзя |
| `lock_stale_force_unlock` | владелец блокировки убит: блокировка снимается с `force_unlock` |
| `lock_released_after_close` | формат lock-файла п. 1.8, после закрытия его нет |
| `history_kept_between_runs` | после перезапуска можно отменить «Добавить инстанс r2» |
| `history_w702_changed_outside` | `.net` изменён вне редактора: W702, история пуста |
| `schematic_w701_damaged_autolayout` | повреждённый JSON: W701 и авторазмещение |
| `autosave_writes_accepted_changes` | автосохранение пишет `.net`, `.sch.json`, `.history.json` |
| `read_lone_cr_e101` | одиночный CR: `input.net:2: error E101` |

---

## К. Транович — MainWindow, CheckerDialog, Settings, ProcessRunner (оболочка)

### `src/shell/settings.py`

- **Строки 10, 13.** Добавлены `import os` и `from pathlib import Path`.
- **Строки 115–127.** Новая функция `_default_command(name)`. В собранной версии
  (`sys.frozen`) она возвращает `[<папка sys.executable>/netlist-editor]` или
  `[…/netlist-checker]`, в Windows с `.exe`. Из исходников — `[sys.executable, "-m", "src.<name>"]`.
- **Строки 200–202, 211–213**, docstring `editor_command` и `checker_command`. Было «По умолчанию
  это [sys.executable, "-m", "src.editor"]». Стало: ключ `paths/…` имеет приоритет, затем идут
  оба варианта по умолчанию.
- **Строка 242.** `return [sys.executable, "-m", f"src.{name}"]` заменено на
  `return _default_command(name)`.

### `src/shell/process_runner.py`

- **Строки 5–6**, docstring модуля. Дописано: рабочая папка дочерних программ — текущая папка
  оболочки.
- **Строки 12–14.** Добавлены `import os`, `import sys` и `from pathlib import Path`.
- **Строки 25–42.** Константа `_PROJECT_ROOT` и функция `_child_environment()`: корень проекта
  ставится первым в `PYTHONPATH` дочерних процессов, в собранной версии окружение не меняется.
  Раньше `-m src.editor` не находился, если оболочку запустили не из корня
  (`cd /tmp && python /путь/main.py`).
- **Строки 97–106**, `run_editor`. Было `started, _pid = QProcess.startDetached(command[0], args)`.
  Стало: экземпляр `QProcess` с `setProgram`, `setArguments`, `setProcessEnvironment` и
  `startDetached()`. Обрабатываются оба варианта ответа PySide6: `bool` и `(bool, pid)`.
- **Строка 159**, `run_checker`. `QProcessEnvironment.systemEnvironment()` заменено на
  `_child_environment()`.

### `src/shell/checker_dialog.py`

- **Строки 67–72**, docstring `build_args`. Описан порядок аргументов как в примере п. 5.3.
- **Строки 76–84.** Разбор `extra_args` через `shlex.split` перенесён в начало. Ошибка «No closing
  quotation» заменена русским «Дополнительные аргументы: не закрыта кавычка или '\' в конце.».
- **Строки 88–91.** Было `args.extend(["--top", state.top, "--format", …])`. Стало: `--top`
  передаётся только при `state.top != "main"`, а `--format` передаётся всегда. Так пример п. 5.3
  получается буквально.
- **Строка 101.** `args.extend(shlex.split(...)); return args` заменено на `return args + extra`.
- **Строки 108–111**, `_validate_launch`. Проверка «имя начинается с `-`» распространена с
  входного файла на библиотеку примитивов: argparse принял бы `-lib.net` за опцию.
- **Строка 364.** Кнопке «Закрыть» добавлен `setObjectName("close_button")`, он нужен тестам.

### `main.py`

- **Строки 1–8.** Добавлен docstring: запуск `python main.py` равносилен `python -m src.shell` и
  работает не только из корня. Автор — К. Транович.

### Тесты

- **Новый файл `tests/shell/test_shell.py`** (610 строк) и `tests/shell/__init__.py`. Раньше
  тестов оболочки не было, теперь их 43:
  - `SettingsTests` (10): значения по умолчанию, сохранение между запусками, повреждённые поля,
    frozen-режим, приоритет `paths/*`;
  - `BuildArgsTests` (11): пример п. 5.3, все опции, `--top`, кавычки, ошибки формы;
  - `CheckerDialogTests` (5);
  - `ProcessRunnerTests` (10): настоящий чекер с кодами 0, 1, 2 и 3, запуск из чужой папки,
    повторный запуск;
  - `MainWindowTests` (7): три кнопки, немодальный диалог, сохранение геометрии.
- **Драйвер `tests/golden/shell/driver.py`** (229 строк), режимы `args`, `fill`, `show` и `run`, и
  общие файлы `tests/golden/shell/common.sh` и `common.bat`.
- **10 эталонных тестов:**
  - `args_example_5_3`, `args_all_options`, `args_extra_quoted`, `args_error_unclosed_quote`,
    `args_from_settings_ini`;
  - `settings_saved_between_runs`;
  - `run_errors_code1`, `run_clean_code0`, `run_missing_file_code3`, `run_unknown_option_code2`.

---

## Общая часть (без автора модуля)

- **Каркас эталонных тестов:**
  - `tests/golden/run_golden.py` (179 строк) — параллельный прогон, `--checker` для собранного
    файла, `--update` для записи эталона;
  - `tests/golden/test_golden.py` — встраивание в pytest;
  - `tests/golden/README.md`, `tests/golden/checker/common.sh` и `common.bat`.
- **Сборка:**
  - `packaging/netlist-studio.spec` — три программы в одной папке `dist/netlist-studio/` с общими
    зависимостями;
  - запускатели `packaging/netlist_shell.py`, `netlist_editor.py`, `netlist_checker.py`;
  - `packaging/requirements.py` — список пакетов для установки через pip;
  - `build.sh` и `build.bat`: окружение, все тесты, PyInstaller, эталонные тесты на собранном
    чекере;
  - `test.sh` и `test.bat`: только тесты.
- **`pyproject.toml`, строки 9–14.** Добавлены группы `dev` (pytest, pytest-qt) и `build`
  (pyinstaller); `uv.lock` перегенерирован.
- **`.gitignore`, строки 34–35.** Добавлено исключение `!packaging/netlist-studio.spec`.
- **README.md:** разделы о запуске программ, тестах и сборке.

## Что не проверено и что требует решения

- **Windows.** `build.bat`, `test.bat`, все `run.bat` и сборка в Windows не запускались:
  проверить было негде.
- **Кнопки собранной оболочки.** Что собранная оболочка запускает редактор и чекер именно нажатием
  кнопок, проверено только частично: через `Settings` и запуском программ.
- **Противоречие в спецификации, п. 1.1 и п. 1.5.** Файл должен быть в ASCII, а примеры п. 1.5
  начинаются с русских комментариев, и чекер даёт на них E108. Поведение оставлено по п. 1.1, тест
  `syntax_e108_tz_example_russian_comment` это фиксирует. Кроме того, строка, в которой не-ASCII
  символ стоит только в комментарии, пропускается парсером целиком: `block main # блок` теряет блок
  `main`. Нужно решить, допускать ли не-ASCII в комментариях.
- **Противоречие в спецификации, п. 2.3 и п. 2.1.** Гарантия обратимости п. 2.3 «для любой модели»
  не выполняется для модели, созданной в редакторе, потому что `==` сравнивает и `SourceLoc`.
  Формулировку п. 2.3 стоит уточнить.
- **Версии без uv.** Если uv не установлен, сборка ставит пакеты через pip и берёт последние
  подходящие версии, а не версии из `uv.lock`.

---

## Как запускать тесты

Все команды выполняются из корня репозитория. Ниже `python` — интерпретатор окружения проекта:
`.venv/bin/python` в Linux, `.venv\Scripts\python` в Windows, или `uv run python`. Тестам с окнами
в Linux без экрана нужна переменная `QT_QPA_PLATFORM=offscreen`, в Windows она не обязательна.

```bash
export QT_QPA_PLATFORM=offscreen     # Linux; в Windows: set QT_QPA_PLATFORM=offscreen
```

Каждый вид прогона состоит из двух частей:
- **юнит-тесты**: `python -m pytest <файлы>`;
- **эталонные тесты**: `python tests/golden/run_golden.py <подстрока имени>`. Прогоняются тесты,
  в имени которых есть хотя бы одна из подстрок.

Один эталонный тест можно запустить и вручную, его командным файлом. Вывод сравнивается с
`expected.out` в той же папке:

```text
sh tests/golden/checker/pin_e501_block_pin_unconnected/run.sh        # Linux
tests\golden\checker\pin_e501_block_pin_unconnected\run.bat          # Windows
```

### Тесты одного модуля

| Модуль (автор) | Юнит-тесты | Эталонные тесты |
| --- | --- | --- |
| PinCheck, SubcircuitCheck (Сальникова) | `python -m pytest tests/checker/test_salnikova_pin_subcircuit.py` | `python tests/golden/run_golden.py checker/pin_ checker/subckt_` |
| SyntaxCheck (Чиркин) | `python -m pytest tests/checker/test_syntax_check.py` | `python tests/golden/run_golden.py checker/syntax_` |
| HierarchyCheck (Чиркин) | `python -m pytest tests/checker/test_hierarchy_check.py` | `python tests/golden/run_golden.py checker/hierarchy_` |
| ModelUtils (Чиркин) | `python -m pytest tests/checker/test_model_utils.py` | — |
| CycleCheck (Большаков) | `python -m pytest tests/checker/test_cycle_check.py` | `python tests/golden/run_golden.py checker/cycle_` |
| CheckerParser (Шифрин) | `python -m pytest tests/checker/test_shifrin_parser.py` | — |
| NetCheck (Шифрин) | `python -m pytest tests/checker/test_shifrin_net.py` | `python tests/golden/run_golden.py checker/net_` |
| CheckerCLI (Шифрин) | `python -m pytest tests/checker/test_shifrin_cli.py tests/checker/test_checker_review.py` | `python tests/golden/run_golden.py checker/cli_` |
| NetlistParser (Бучилкин) | `python -m pytest tests/core/test_parser.py` | `python tests/golden/run_golden.py checker/format_` |
| NetlistSerializer (Бучилкин) | `python -m pytest tests/core/test_serializer.py` | — |
| HierarchyWalker (Бучилкин) | `python -m pytest tests/core/test_hierarchy.py` | — |
| NetlistModel (Криворучко) | `python -m pytest tests/core/test_model_types.py tests/core/test_model_entities.py tests/core/test_model_netlist.py` | `python tests/golden/run_golden.py format_diagnostic_json` |
| Canvas (Пронин) | `python -m pytest tests/editor/test_canvas.py` | `python tests/golden/run_golden.py editor/schematic_invalid editor/undo_` |
| BlockList (Пронин) | `python -m pytest tests/editor/test_block_list.py` | — |
| ToolPalette (Пронин) | `python -m pytest tests/editor/test_tool_palette.py` | — |
| EditorMainWindow (Пронин) | `python -m pytest tests/editor/test_main_window.py` | `python tests/golden/run_golden.py editor/open_ editor/reject_ editor/roundtrip_ editor/format_` |
| FileManager (Акрамов) | `python -m pytest tests/editor/test_editor_file_manager.py` | `python tests/golden/run_golden.py editor/lock_ editor/read_ editor/schematic_w701` |
| UndoStack (Акрамов) | `python -m pytest tests/editor/test_editor_undo_stack.py` | `python tests/golden/run_golden.py editor/history_` |
| Autosave (Акрамов) | `python -m pytest tests/editor/test_editor_autosave.py` | `python tests/golden/run_golden.py editor/autosave_` |
| Settings (Транович) | `python -m pytest tests/shell/test_shell.py -k SettingsTests` | `python tests/golden/run_golden.py shell/settings_ shell/args_from_settings` |
| CheckerDialog (Транович) | `python -m pytest tests/shell/test_shell.py -k "BuildArgsTests or CheckerDialogTests"` | `python tests/golden/run_golden.py shell/args_` |
| ProcessRunner (Транович) | `python -m pytest tests/shell/test_shell.py -k ProcessRunnerTests` | `python tests/golden/run_golden.py shell/run_` |
| MainWindow (Транович) | `python -m pytest tests/shell/test_shell.py -k MainWindowTests` | — |

### Тесты одной части проекта

| Часть | Юнит-тесты | Эталонные тесты |
| --- | --- | --- |
| Ядро (`src/core`) | `python -m pytest tests/core` | `python tests/golden/run_golden.py checker/format_` |
| Чекер (`src/checker`) | `python -m pytest tests/checker` | `python tests/golden/run_golden.py checker/` |
| Собранный чекер | — | `python tests/golden/run_golden.py --checker dist/netlist-studio/netlist-checker checker/` |
| Редактор (`src/editor`) | `python -m pytest tests/editor` | `python tests/golden/run_golden.py editor/` |
| Оболочка (`src/shell`) | `python -m pytest tests/shell` | `python tests/golden/run_golden.py shell/` |

### Тесты всего проекта

| Что | Linux | Windows |
| --- | --- | --- |
| Все юнит-тесты и эталонные тесты одной командой | `sh test.sh` | `test.bat` |
| То же вручную | `python -m pytest` | `python -m pytest` |
| Только эталонные тесты (110 штук) | `python tests/golden/run_golden.py` | `python tests\golden\run_golden.py` |
| Полная сборка: тесты, PyInstaller, тесты собранного чекера | `sh build.sh` | `build.bat` |

`test.sh`/`test.bat` передают свои аргументы pytest, например `sh test.sh tests/checker -x`.
Код выхода 0 означает, что все тесты прошли. При расхождении `run_golden.py` печатает разницу
между `expected.out` и фактическим выводом и завершается с кодом 1.
