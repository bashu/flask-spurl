# Tasks

## 1. Паритетные тесты пустых и `None` значений (TDD)

- [x] 1.1 В `tests/test_builder.py` добавить тесты для `""` в non-query аргументах по эталону django-spurl: `base` сбрасывает URL; `scheme`/`scheme_from`/`host`/`host_from`/`port` оставляют компонент без изменений (включая источник без схемы/хоста); `auth` удаляет учётные данные; `path`/`path_from` и `fragment`/`fragment_from` очищают компонент; `add_path`/`add_path_from` добавляют `/`; `port_from` удаляет порт; `remove_query_params_except` удаляет все параметры; `secure` выбрасывает `ValueError`. Проверка: `uv run pytest tests/test_builder.py -q` показывает ожидаемые падения на текущей реализации.
- [x] 1.2 В `tests/test_builder.py` добавить тесты эквивалентности `None` и `""` для всех аргументов (включая элементы list/tuple), в том числе `base=None` → `""`, `secure=None` → `ValueError` с `''` в сообщении. Проверка: новые тесты падают до исправления.

## 2. Исправление builder

- [x] 2.1 В `src/flask_spurl/builder.py` нормализовать `None` → `""` в `URLBuilder.build()` для каждого применяемого значения, включая элементы list/tuple, и убрать передачу `None` в `URLObject`. Проверка: `uv run pytest tests/test_builder.py -q` проходит.
- [x] 2.2 В `src/flask_spurl/builder.py` добавить проверки наличия компонента в `handle_scheme_from` и `handle_host_from`, чтобы пустой источник или URL без схемы/хоста оставлял текущий компонент без изменений. Проверка: `uv run pytest -q` проходит полностью, включая `tests/test_extension.py`.

## 3. Документация и проверки

- [x] 3.1 Обновить `CHANGES.rst` (unreleased) записью о нормализации `None`/пустых значений для non-query аргументов, явно отметив изменение результата для `base=None` и сообщения для `secure=None`. Проверка: `uvx --from docutils --with pygments docutils CHANGES.rst /dev/null --halt=warning` проходит без предупреждений.
