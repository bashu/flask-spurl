# Tasks

## 1. Parity tests (TDD)

- [x] 1.1 In `tests/test_builder.py`, add multidict tests for `query`, `add_query`, `set_query` and `toggle_query` using a Werkzeug `MultiDict` with repeated names; cover every scenario of "Multidict query values are preserved". Verify that the new tests fail on the current implementation.
- [x] 1.2 In `tests/test_builder.py`, update the `secure` error-message expectations to start with `Invalid spurl secure value:`, including the `None`/empty-value case. Verify that the updated tests fail before the message change.
- [x] 1.3 In `tests/test_extension.py`, add tests that missing Jinja variables (`Undefined`) behave as empty strings for `base`, another argument, a list item and a mapping value; that `StrictUndefined` still raises `UndefinedError`; and that `DebugUndefined` keeps its marker. Update the existing undefined `secure` message expectation. Verify that the new tests fail before the wrapper is added.

## 2. Implementation

- [x] 2.1 In `src/flask_spurl/extension.py`, register a `spurl(**arguments)` wrapper that normalizes Jinja `Undefined` values via `str()` recursively through list, tuple and mapping values before calling `build_url`. Verify with `uv run pytest tests/test_extension.py -q`.
- [x] 2.2 In `src/flask_spurl/builder.py`, handle multidict-like mappings exposing `lists()` in `parse_query()` so repeated values and order are preserved, and make `handle_toggle_query` use the last value for such mappings. Verify with `uv run pytest tests/test_builder.py -q`.
- [x] 2.3 In `src/flask_spurl/builder.py`, change the `secure` `ValueError` message prefix to `Invalid spurl secure value:`. Verify with `uv run pytest -q` that the full suite passes.

## 3. Documentation

- [x] 3.1 Update `CHANGES.rst` (unreleased) with the undefined-variable, multidict and `secure` message changes; clarify `README.rst` that missing variables follow Jinja undefined semantics and that repeated request arguments from `request.args` are preserved. Verify with `uvx --from docutils --with pygments docutils CHANGES.rst /dev/null --halt=warning` and `uv run pytest -q`.
