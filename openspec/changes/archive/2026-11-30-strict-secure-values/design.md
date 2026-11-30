# Design

## Context

`convert_to_boolean()` in `src/flask_spurl/builder.py` returns the value for booleans, `bool(TRUE_RE.match(value))` for
strings, and `None` for anything else. `handle_secure()` treats every falsy result as `http`. It is the only caller.
See proposal.md for the motivation and specs/ for the behavior.

## Goals / Non-Goals

**Goals:**

- An unrecognised `secure` value fails with a clear error at the call site.

**Non-Goals:**

- No new accepted spellings such as `yes`, `no`, `1` or `0`. The accepted set stays the four words django-spurl documents,
  plus their opposites, so a template is never read in two ways.
- No special handling of Jinja `Undefined` in the builder. It is not a `str` or `bool`, so it is rejected like any other
  value, and the builder stays free of Jinja imports.
- No change to other arguments.

## Decisions

### Raise, don't warn

`ValueError` instead of `warnings.warn`. flask-spurl is at 0.x with a single release, so a breaking change costs little.
A warning would keep the silent `https` → `http` downgrade working in production, where warnings are rarely seen.
Alternative: warn in 0.2.0 and raise in 0.3.0, as proposed for django-spurl in issue #38. Rejected: two releases of extra
code for a project with almost no users yet.

### `convert_to_boolean` returns `bool` or raises

It keeps its name and accepts `object`, but now returns only `bool`: `True` for `True` and `true`/`on`, `False` for
`False` and `false`/`off`, and raises `ValueError` for anything else. A second regex for the false words is added next to
`TRUE_RE`. `handle_secure` calls it directly, so the error comes from one place.

### Error message

`f"Invalid secure value: {value!r}. Use True, False, 'true', 'on', 'false' or 'off'."` The `repr` shows the exact value,
including quotes and case, and for Jinja undefined variables it reads `Undefined`. The value comes from the template
author, not from secrets, so putting it in the message is safe.

## Risks / Trade-offs

- [Templates that pass other values to `secure` break after upgrading] → The CHANGES entry is marked as breaking and lists
  the accepted values. `request.is_secure` (a boolean) is unaffected.
- [`ValueError` from a template is harder to trace than a template syntax error] → The message names the argument and the
  value, which is enough to find the call.
