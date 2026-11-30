# Tasks

## 1. Strict `secure`

- [x] 1.1 In `src/flask_spurl/builder.py`, make `convert_to_boolean` return `bool` only: add a `FALSE_RE` for `false`/`off` next to `TRUE_RE`, and raise `ValueError` with the message from design.md for any other value. Update its docstring and annotations, and keep `handle_secure` as the only caller. Verify with task 1.2.
- [x] 1.2 In `tests/test_builder.py`, update `test_convert_to_boolean` to the accepted values (including `"OFF"`) and add a parametrized test that `build_url(base=..., secure=...)` raises `ValueError` with `match=` on the value for `"yes"`, `"1"`, `None` and `1`. Cover every scenario of the modified "Scheme" requirement in `specs/url-builder/spec.md`. Verify that `uv run pytest` passes.
- [x] 1.3 In `tests/test_extension.py`, add a test that `{{ spurl(base="https://example.com", secure=missing) }}` with an undefined `missing` raises `ValueError` whose message contains `Undefined`. Verify that `uv run pytest` passes.

## 2. Documentation

- [x] 2.1 In `README.rst`, update the `secure` entry to list the accepted values and say that anything else raises `ValueError`. Add one sentence to the "Escaping and security" or usage section saying that `app.jinja_env.undefined = jinja2.StrictUndefined` makes missing variables in other arguments fail too. Verify that `uvx --from docutils --with pygments docutils README.rst /dev/null --halt=warning` passes.
- [x] 2.2 Add a `0.2.0 (unreleased)` entry at the top of `CHANGES.rst` that marks the `secure` change as breaking and lists the accepted values. Verify with the same docutils command on `CHANGES.rst`.
