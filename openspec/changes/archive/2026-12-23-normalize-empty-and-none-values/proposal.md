# Proposal

## Why

В `build_url()` пустые строки и `None` для non-query аргументов ведут себя непоследовательно и расходятся с django-spurl: `base=None` даёт буквальную строку `"None"`, `host=None`, `path=None`, `scheme=None`, `fragment=None`, `auth=None`, `add_path=None`, `port=None`, `port_from=""`, `host_from=""` и `remove_query_params_except=None` вызывают `TypeError`/`AttributeError`/`ValueError`, а `scheme_from` без схемы в исходном URL сбрасывает `https` на `http`. В django-spurl `None` приводится к `""` до вызова обработчика, и каждый обработчик детерминированно обрабатывает пустое значение.

## What Changes

- Нормализовать `None` в `""` на границе применения каждого аргумента, включая элементы list/tuple, по образцу `apply_argument()` в django-spurl.
- Привести поведение non-query обработчиков для пустого значения к django-spurl: `base` сбрасывает URL; `scheme`/`scheme_from`/`host`/`host_from`/`port` оставляют компонент без изменений (в том числе когда в исходном URL нет схемы или хоста); `auth` удаляет учётные данные; `path`/`path_from` и `fragment`/`fragment_from` очищают компонент; `add_path`/`add_path_from` добавляют завершающий `/`; `port_from` удаляет порт, если в исходном URL его нет; `remove_query_params_except` удаляет все query-параметры; `secure` отклоняет пустое значение с `ValueError`.
- Убрать неявную опору `*_from`-обработчиков на `URLObject(None)` — передавать нормализованную строку.
- Добавить parity-тесты в `tests/test_builder.py`, обновить дельта-спеку `url-builder` и `CHANGES.rst`.

Явно отмечаемые изменения наблюдаемого поведения (обратная несовместимость для некорректных вызовов): `base=None` теперь возвращает `""` вместо `"None"`; сообщение `ValueError` для `secure=None` содержит `''` вместо `None`; вызовы с `None` вместо non-query аргументов больше не падают с `TypeError`/`AttributeError`, а ведут себя как с `""`.

## Non-Goals

- Не исправлять остальные расхождения компонентов за пределами пустых/`None` значений (это отдельная группа).
- Не добавлять Jinja-специфичную обработку `Undefined` и не менять поведение шаблонного расширения.
- Не менять публичный API `build_url()` и набор поддерживаемых аргументов.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `url-builder`: уточнить Requirements для `base`, `scheme`, `auth`, `host and port`, `path`, `fragment`, `remove query parameters` и добавить правило эквивалентности `None` и пустой строки.

## Impact

- Код: `src/flask_spurl/builder.py` (`build`, `handle_*` для non-query аргументов).
- Тесты: `tests/test_builder.py` (parity-кейсы для `""` и `None`).
- Спека: `openspec/changes/normalize-empty-and-none-values/specs/url-builder/spec.md` (delta spec).
- Документация: `CHANGES.rst` (unreleased).
