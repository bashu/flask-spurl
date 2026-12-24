# Design

## Context

`src/flask_spurl/builder.py` builds URLs without knowing about any web framework; `src/flask_spurl/extension.py` registers
`build_url` as the Jinja global `spurl`. After `fix-query-param-handling` and `normalize-empty-and-none-values`, all
arguments match django-spurl for strings, `None` and `""`. Three gaps remain:

- Jinja resolves a missing variable to `jinja2.Undefined`, which is neither `None` nor `""`. The builder passes it to
  `urlobject`, where it raises `UndefinedError`, `TypeError` or `ValueError` depending on the argument. django-spurl
  resolves missing variables to `""` before calling any handler.
- Werkzeug `MultiDict` (for example `request.args`) is a `Mapping` whose `items()` yields one value per key. The current
  query parsing therefore drops repeated values, while django-spurl preserves them from a Django `QueryDict`.
- `convert_to_boolean()` raises `ValueError("Invalid secure value: ...")` instead of django-spurl's
  `"Invalid spurl secure value: ..."`.

Motivation and scope are in `proposal.md`; requirements are in `specs/`.

## Goals / Non-Goals

**Goals:**

- Default Jinja undefined values behave like `""` for every `spurl` argument, including nested values in list, tuple and
  mapping arguments.
- Multidict query arguments preserve repeated values and order for `query`, `add_query`, `set_query`, and use the last
  value per name for `toggle_query`.
- `secure` error message matches django-spurl wording.

**Non-Goals:**

- Do not make `builder.py` import Jinja or depend on Jinja undefined types; direct `build_url()` calls in Python keep
  their current behavior.
- Do not change intentional Flask-port differences: no `{% spurl %}` tag, no template rendering of values, no
  `autoescape` argument, `TypeError` for unknown arguments, or `secure` strictness.
- Do not rework non-query error messages other than `secure`.

## Decisions

### Normalize undefined values in the Flask extension, not in the builder

`extension.py` will register a thin `spurl(**arguments)` wrapper instead of `build_url` directly. The wrapper converts
values before calling `build_url`:

- For `isinstance(value, jinja2.Undefined)`, it uses `str(value)`. This single call gives the right behavior for every
  Jinja undefined flavor: plain `Undefined` and `ChainableUndefined` stringify to `""`, `DebugUndefined` stringifies to
  its `{{ missing }}` marker, and `StrictUndefined` raises `UndefinedError` as documented.
- Lists, tuples and mapping values are normalized recursively; mapping keys are left untouched so non-string keys stay
  supported.
- The wrapper has the same `**arguments` interface as `build_url`, so templates and the extension spec are unchanged.

Alternative: check `isinstance(item, Undefined)` inside `builder.py`. Rejected: it couples the framework-independent
builder to Jinja and would also normalize values passed directly from Python code, which is not a template concern.

Alternative: special-case `StrictUndefined` and `Undefined` subclasses by type. Rejected: `str()` already implements the
intended rendering semantics for all built-in undefined classes and future subclasses that follow them.

### Handle multidicts by grouping values through `lists()`

Werkzeug `MultiDict` and Django `QueryDict` both expose `lists()`, yielding `(name, [values])` pairs. In `parse_query()`,
when a mapping provides `lists`, build `{name: values}` and pass it to `QueryString().set_params()`. `urlobject` already
handles list values by emitting repeated parameters in order, so no new query algorithm is needed.

- `query`, `add_query` and `set_query` all go through `parse_query()`/`_query_items()`, so they gain multidict support
  automatically.
- `handle_toggle_query` keeps its mapping branch for plain dicts so pair values such as `{"bar": ("first", "second")}`
  still work. For a mapping with `lists()`, it collapses each name to its last value before toggling, matching
  `QueryDict.items()` in django-spurl.
- Alternative: check for `werkzeug.datastructures.MultiDict` explicitly. Rejected: the builder should not depend on
  Werkzeug, and duck-typing `lists()` covers Django's `QueryDict` too.

### Align the secure error message prefix

Change the message in `convert_to_boolean()` to `Invalid spurl secure value: ...`. Tests, the delta spec and the
extension test expectation are updated accordingly.

## Risks / Trade-offs

- [`secure` error message changes] → Intentional wording alignment; noted in `CHANGES.rst` as a behavior change.
- [Missing Jinja variables that previously raised now act as empty values] → This matches django-spurl and the existing
  README; `StrictUndefined` remains available for callers who want failures.
- [Multidict grouping relies on `lists()`] → Only mappings that expose it are changed; plain dicts, custom mappings and
  list-valued mappings keep the existing path, covered by existing tests.
- [Wrapper recursion copies containers] → Only when constructing normalized arguments; inputs are not mutated.

## Migration Plan

1. Add failing tests for undefined values, multidicts and the `secure` message.
2. Implement the wrapper in `extension.py`, multidict support and error wording in `builder.py`.
3. Run the full pytest suite, update `CHANGES.rst` and `README.rst` where behavior needs clarifying, validate specs.
