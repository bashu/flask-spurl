# Tasks

## 1. Паритетные тесты query-операций (TDD)

- [x] 1.1 В `tests/test_builder.py` добавить/обновить тесты для `query`/`add_query`/`set_query`/`toggle_query` и `*_from`: повторяющиеся параметры (строка и mapping с list-значениями), flag-параметры без значения, пустой ввод (`""`/URL без query) не меняет query там, где это требуется, mapping-ключ `self` и нестроковые ключи, `set_query` с повторяющимися значениями одного имени. Проверка: новые тесты падают на текущей реализации ожидаемыми расхождениями.
- [x] 1.2 В `tests/test_builder.py` добавить parity-кейсы для `None` в query-аргументах (`query/add_query/set_query/toggle_query/remove_query_param/query_from/add_query_from/set_query_from`) в соответствии с django-spurl semantics. Проверка: тесты покрывают сценарии delta-спеки и падают до исправления.

## 2. Исправление builder

- [x] 2.1 В `src/flask_spurl/builder.py` переработать query-обработку: парсинг строк с сохранением повторов/flag-параметров, передача mapping в urlobject позиционно (`{**mapping}`), поддержка `None` как пустого значения в query-хендлерах, корректная замена параметров в `set_query`/`set_query_from` без потери повторов. Проверка: `uv run pytest tests/test_builder.py -q` проходит.
- [x] 2.2 Убедиться, что существующее поведение non-query аргументов не затронуто (точечный прогон связанных тестов или весь `tests/test_builder.py`/`tests/test_extension.py` при необходимости). Проверка: `uv run pytest -q` проходит полностью.

## 3. Документация

- [x] 3.1 Обновить `CHANGES.rst` (unreleased) краткой записью о фиксе query-поведения (повторы/flag/`self`/non-string keys/empty-None parity для query-аргументов), без лишних обещаний про non-query группы. Проверка: `uvx --from docutils --with pygments docutils CHANGES.rst /dev/null --halt=warning` проходит.
