# Proposal

## Why

Three parity gaps with django-spurl remain after the query and empty-value fixes:

- A missing Jinja template variable resolves to `jinja2.Undefined`, not `None` or `""`. Unlike django-spurl, where a
  missing variable resolves to an empty string before any handler runs, `spurl(...)` raises `UndefinedError`, `TypeError`
  or `ValueError` for many arguments, or produces a wrong value. `README.rst` already promises that a missing variable
  quietly acts as an empty string, so the implementation does not match the documented behavior.
- A Werkzeug `MultiDict` such as `request.args` passed to `query`, `add_query` or `set_query` keeps only one value per
  repeated name. django-spurl preserves repeated values from Django's `QueryDict`; Flask requests use `MultiDict` for the
  same purpose.
- `secure` rejects invalid values with `"Invalid secure value: ..."`, while django-spurl uses
  `"Invalid spurl secure value: ..."`.

## What Changes

- **BREAKING (edge behavior):** Register a wrapper around `build_url` as the Jinja `spurl` global in `extension.py`. The
  wrapper stringifies Jinja undefined values before calling the builder (`Undefined` and `ChainableUndefined` become
  `""`, `DebugUndefined` keeps its marker string, `StrictUndefined` still raises `UndefinedError`), including list/tuple
  items and mapping values. `build_url` remains independent of Jinja.
- Accept mappings that carry repeated keys through `lists()` (Werkzeug `MultiDict`/`ImmutableMultiDict`, Django
  `QueryDict`): `query`, `add_query` and `set_query` preserve every value and its order, and `toggle_query` uses the last
  value of each name like `QueryDict.items()`.
- **BREAKING (message):** Change the `secure` `ValueError` message prefix to `Invalid spurl secure value:` to match
  django-spurl.
- Add parity tests in `tests/test_builder.py` and `tests/test_extension.py`, update the `url-builder` and
  `flask-integration` delta specs, `CHANGES.rst`, and clarify `README.rst`.

Differential probes of 1,692 non-empty string cases across all non-query arguments found no other differences, so only
the gaps above are in scope.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `url-builder`: multidict query mappings preserve repeated values; `secure` error message wording matches django-spurl.
- `flask-integration`: undefined Jinja template variables are treated as empty strings by `spurl`, except for
  `DebugUndefined` and `StrictUndefined`.

## Impact

- Code: `src/flask_spurl/extension.py` (Jinja wrapper), `src/flask_spurl/builder.py` (multidict query parsing and error
  message).
- Tests: `tests/test_builder.py`, `tests/test_extension.py`.
- Docs: `CHANGES.rst`, `README.rst`.
- No new dependencies; Werkzeug is already a Flask dependency, and Jinja imports stay in the extension module.
