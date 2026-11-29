# Proposal

## Why

The repository holds django-spurl 0.6.9, a Django template tag for building and changing URLs. We want a Flask version of it.
Flask's own `url_for()` can only build URLs for named routes. It cannot change an existing URL: add or replace query
parameters, toggle a sort order, switch the scheme, and so on. The Django tag also has a template injection flaw: every string
argument, including values taken from the template context, is rendered again as a template. The port must not carry it over.

## What Changes

- **BREAKING** Replace the Django `{% spurl %}` tag with a Jinja global function `spurl(**kwargs)`. A Flask extension `Spurl`
  (`Spurl(app)` or `init_app(app)`) registers it.
- Keep the argument names and their meaning from django-spurl: `base`, `auth`, `secure`, `scheme`, `host`, `port`, `path`,
  `add_path`, `fragment`, `query`, `add_query`, `set_query`, `toggle_query`, `remove_query_param`,
  `remove_query_params_except`, and the `*_from` variants. Arguments are applied in the order they are passed. Strings and
  dicts are accepted where the tag accepted them.
- **BREAKING** Some Django syntax is replaced with plain Jinja:
  - `as var` becomes `{% set var = spurl(...) %}`;
  - escaped inner tags (`{\% ... %\}`) become Jinja expressions, for example `path=url_for("index")`;
  - the `autoescape` argument is removed, and escaping is left to the Jinja environment;
  - a keyword that is passed more than once becomes a list value, for example `add_query=["c=d", "e=f"]`.
- **BREAKING** String arguments are never rendered as templates (this fixes the template injection).
- **BREAKING** An unknown argument or a call with no arguments raises `TypeError`. The Django tag silently ignored unknown
  arguments.
- The URL building moves into a module that does not depend on Flask, so it can also be called from Python code.
- **BREAKING** Packaging: the distribution is renamed `flask-spurl` and the import package `flask_spurl`. The project moves to
  a `src` layout built with `hatchling`. Runtime dependencies are only `flask` and `urlobject`. Python 3.12+.
- Remove Django code and tooling: `templatetags/`, `models.py`, the test settings and urls, `pytest-django`, `django-stubs`,
  the ruff `DJ` rules and the Django isort section, and the mypy Django plugin. In pre-commit, replace `django-upgrade` with
  `pyupgrade`. Rebuild the tox and CI matrix for Python 3.12–3.15.
- Rewrite README and CHANGES for Flask.

## Capabilities

### New Capabilities

- `url-builder`: building a URL from ordered keyword arguments: what each argument means, the defaults, and how bad input is
  handled. This part does not depend on any framework.
- `flask-integration`: registering `spurl` in a Flask app's Jinja environment, how it is used in templates, and how its output
  is escaped.

### Modified Capabilities

None: `openspec/specs/` is empty.

## Impact

- Code: `spurl/` is replaced by `src/flask_spurl/`, and the tests move from `spurl/tests/` to `tests/`.
- Public API: a new package, not backward compatible with django-spurl templates.
- Dependencies: `django` is removed and `flask` is added. `urlobject` stays (latest release 3.0.0, 2025-07-11).
- Tooling: `pyproject.toml`, `tox.ini`, `.github/workflows/test.yml`, `.pre-commit-config.yaml`, `.versionflow`.
