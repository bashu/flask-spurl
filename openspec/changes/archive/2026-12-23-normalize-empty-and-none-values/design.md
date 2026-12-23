# Design

## Context

После группы 1 (`fix-query-param-handling`) query-аргументы в `src/flask_spurl/builder.py` уже согласованы с django-spurl, но non-query аргументы получают `None` напрямую и передают его в `urlobject` или строковые методы. В django-spurl `SpurlURLBuilder.apply_argument()` приводит `None` к `""` до вызова любого `handle_*`, а каждый обработчик явно определяет поведение для `""`. Эталон: `../django-spurl/src/spurl/templatetags/spurl.py`. Мотивация и scope: `proposal.md`; требования: `specs/url-builder/spec.md`.

## Goals / Non-Goals

**Goals:**

- Эквивалентность `None` и `""` для всех аргументов `build_url()`, включая элементы list/tuple.
- Поведение non-query обработчиков для пустого значения, совместимое с django-spurl.
- Отсутствие падений `TypeError`/`AttributeError`/`ValueError` на пустых/`None` значениях там, где django-spurl их не выбрасывает.

**Non-Goals:**

- Не менять обработку непустых значений и прочие расхождения компонентов (отдельная группа).
- Не менять поведение Jinja-расширения и обработку `Undefined`.
- Не менять публичный API и набор аргументов.

## Decisions

### Нормализовать `None` в `""` в одном месте — в `URLBuilder.build()`

- В цикле применения аргументов перед вызовом `handler(item)` выполнять `if item is None: item = ""`. Это точная копия границы `apply_argument()` в django-spurl и исключает дублирование проверок в каждом обработчике.
- Нормализация применяется к каждому элементу list/tuple, так как разворачивание списков происходит в том же цикле.
- После нормализации все `handle_*` получают `str` (или другой не-`None` тип для `secure`/`port`/query-mapping), поэтому `URLObject(value)` больше не получает `None`.
- Альтернатива: нормализовывать в каждом обработчике. Отклонено: дублирование и риск пропустить аргумент.

### В `*_from`-хендлерах проверять наличие компонента в исходном URL

- `handle_scheme_from`: применять `with_scheme(url.scheme)` только если `url.scheme` непуста, иначе пустой источник сбрасывал бы `https` на `http` через `set_sensible_defaults()`.
- `handle_host_from`: применять `with_hostname(url.hostname)` только если `url.hostname` непуст, иначе `urlobject` падает при `None`.
- Остальные `*_from` (`port_from`, `path_from`, `add_path_from`, `fragment_from`, query-`*_from`) уже корректно отрабатывают пустой источник при `URLObject("")`; `handle_add_path_from` использует `removeprefix("/")`, что безопасно для `""`.
- Альтернатива: общий `if not value: return` для всех `*_from`. Отклонено: `port_from=""`, `path_from=""`, `fragment_from=""`, `query_from=""` в django-spurl меняют компонент, а не игнорируют ввод.

### Явно сохранить отказ для `secure=""` / `secure=None`

- `convert_to_boolean()` уже выбрасывает `ValueError` с текстом `Invalid secure value: ...`. После нормализации `None` → `""` сообщение для `secure=None` будет содержать `''`, как в django-spurl.
- Префикс сообщения (`Invalid secure value` против `Invalid spurl secure value`) и формулировки других ошибок не выравниваются в этой группе.

## Risks / Trade-offs

- [Изменение сообщения `ValueError` для `secure=None`] → Это прямое следствие нормализации `None`; зафиксировано в delta-спеке и `CHANGES.rst` как наблюдаемое изменение.
- [Изменение результата для `base=None`: `"None"` → `""`] → Исправление несовместимости с django-spurl; зафиксировано в спека-сценарии.
- [Нормализация в `build()` не затрагивает прямые вызовы `handle_*`] → Обработчики не входят в публичный API; query-обработчики из группы 1 уже толерантны к `None`.

## Migration Plan

- Добавить parity-тесты, убедиться в их падении на текущей реализации, затем внести минимальный фикс в `builder.py`.
- Прогнать `uv run pytest -q` и проверить `CHANGES.rst` через `docutils`.
- Обновить `CHANGES.rst` (unreleased) с явным указанием изменений наблюдаемого поведения.
