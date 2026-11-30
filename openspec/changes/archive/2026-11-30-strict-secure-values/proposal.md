# Proposal

## Why

`secure` treats every value other than `True`, `"true"` or `"on"` as false. A natural value such as `"yes"` or `"1"`, or a
missing template variable, silently gives `http` and can downgrade an `https` URL without any error. The same behavior in
django-spurl is reported in https://github.com/j4mie/django-spurl/issues/38.

## What Changes

- **BREAKING** `secure` accepts only booleans and the strings `true`, `on`, `false` and `off` (in any case). Any other value
  (for example `"yes"`, `"1"`, `None`, or a Jinja undefined variable) raises `ValueError`, and the message names the value.
  In flask-spurl 0.1.0 and in django-spurl these values meant `http`.
- README: describe the accepted `secure` values, and note that `StrictUndefined` makes missing template variables fail
  loudly in the other arguments too.
- CHANGES: a `0.2.0 (unreleased)` entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `url-builder`: the "Scheme" requirement changes. `secure` rejects values it does not recognise instead of treating them
  as false.

## Impact

- Code: `src/flask_spurl/builder.py` (`convert_to_boolean`, `handle_secure`).
- Tests: `tests/test_builder.py`.
- Docs: `README.rst`, `CHANGES.rst`.
- Users: templates that pass other values to `secure` now get an error instead of `http`. `request.is_secure` and literal
  `True`/`False` keep working.
