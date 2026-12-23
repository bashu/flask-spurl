# Proposal

## Why

Обработка query-параметров в `build_url()` расходится с поведением django-spurl: повторяющиеся параметры теряются, валидные имена вроде `self` и нестроковые ключи вызывают ошибки, а пустые/`None` значения для query-аргументов дают неверный результат или исключение. Это ломает портируемость шаблонов/вызовов и делает часть корректных случаев из django-spurl недоступной во Flask-версии.

## What Changes

- Исправить `query`, `add_query`, `set_query`, `toggle_query` и `*_from`-варианты для query так, чтобы они сохраняли повторяющиеся параметры и порядок/семантику, совместимую с django-spurl.
- Исправить передачу mapping-значений в urlobject: поддержать ключи `self` и нестроковые ключи (как в django-spurl), не ломая обработку обычных dict.
- Нормализовать пустые/`None` значения для query-операций: пустой ввод не должен портить query там, где django-spurl оставляет его без изменений; `None`/отсутствующее значение должно трактоваться как пустое значение там, где это соответствует semantics django-spurl.
- Добавить/обновить тесты `tests/test_builder.py` под parity-кейсы django-spurl для query-аргументов (повторы, flag-параметры, `self`/числовые ключи, пустые значения, `None`).

Группа 1 только: scheme/host/port/path/fragment/auth/`None`-семантика вне query и Jinja/README-поведение фиксируются отдельными изменениями.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `url-builder`: уточнить требования к query-операциям (сохранение повторяющихся параметров, поддержка допустимых имён/ключей, поведение для пустых и `None` значений) в соответствии с django-spurl.

## Impact

- Код: `src/flask_spurl/builder.py` (`parse_query`, `handle_query*`, `handle_add_query*`, `handle_set_query*`, `handle_toggle_query*`, возможно общая нормализация значений).
- Тесты: `tests/test_builder.py` (новые parity-кейсы по query).
- Спека: `openspec/changes/fix-query-param-handling/specs/url-builder/spec.md` (delta spec).
- API/зависимости: публичный API `build_url()` и набор аргументов не меняются; зависимость от `urlobject` остаётся.
