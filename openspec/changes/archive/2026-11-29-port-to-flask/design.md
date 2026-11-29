# Design

## Context

Today the repository is django-spurl 0.6.9:

- `spurl/templatetags/spurl.py` (281 lines) holds the tag parser, a `SpurlURLBuilder` class with one `handle_<arg>` method
  per argument, and a second render pass through Django's lexer and parser for "inner" templates;
- `spurl/tests/test_templatetags.py` holds 61 tests that render template strings;
- packaging uses setuptools, a flat layout and Django dependencies. Tooling: tox with a Django factor, a GitHub Actions
  matrix for Python 3.11–3.15, pre-commit with `django-upgrade`, and `.versionflow`.

Most of the tag code exists only because Django templates cannot call functions with arguments. Jinja can, so only the
URL logic is ported. See proposal.md for the motivation and specs/ for the behavior.

## Goals / Non-Goals

**Goals:**

- Keep the URL logic separate from Flask, so the extension module is only a thin layer.
- Keep the urlobject calls the same as in the original handlers, so results match django-spurl character for character.

**Non-Goals:**

- No compatibility layer for django-spurl templates (`as var`, `{\% %\}`, `autoescape=`).
- No custom Jinja tag syntax (`{% spurl ... %}`).
- No URL validation or scheme filtering beyond what the original did.
- No `docs/` site. README is enough for the current scope.

## Decisions

### Package layout

```
src/flask_spurl/
  __init__.py     # __version__, re-exports Spurl and build_url
  builder.py      # URLBuilder, build_url(), convert_to_boolean(); no Flask imports
  extension.py    # Spurl extension
tests/
  conftest.py     # Flask app fixture and a callable render fixture
  test_builder.py
  test_extension.py
```

The import name is `flask_spurl`, following the naming rule in Flask's extension development guide
(`Flask-Name` → `flask_name`). Alternative: keep `spurl`. That name is shorter, but it collides with the django-spurl
import name when both are installed.

### Template function, not a Jinja extension or filter

`spurl` is added with `app.add_template_global(build_url, name="spurl")`. Jinja calls take keyword arguments, and
`{% set %}` covers `as var`.
- A `jinja2.ext.Extension` with its own `{% spurl %}` parser would copy the old syntax, but it brings back the hardest
  part of the code and gives no benefit.
- Filters (`url | set_query(...)`) read well when chained, but they would be a different API, and the user asked to
  stay as close to django-spurl as possible.

### Builder keeps per-argument handlers with a strict dispatch

`URLBuilder` keeps one `handle_<name>` method per argument, as in the original, so each piece of behavior is easy to find
next to the old code. Arguments are dispatched through an explicit set of supported names. An unknown name raises
`TypeError` before anything is built. The original silently skipped unknown arguments, which hides typos. Arguments are
applied in `kwargs` order, which Python keeps.

### Repeated arguments as list values

Django allowed `add_query="a=1" add_query="b=2"`, but a Python call does not allow the same keyword twice. A `list` or
`tuple` value is applied once per item. This is safe because no argument takes a list or tuple as a single value:
`toggle_query` pairs live inside a dict or a string, never at the top level.
- Alternative: positional `(name, value)` pairs. They keep any mixed order, but they are clumsy in templates.
- Alternative: chaining `spurl(base=spurl(...), ...)`. This still works, and is shown in README for unusual orderings.

### No second template pass; escaping left to Jinja

`prepare_value`, `unescape_tags`, `compile_string` and `render_template` are removed, and values are used as given. Jinja
expressions (`~`, `url_for()`, variables) already cover what inner tags were for. `build_url` returns a plain `str`, so
Jinja autoescape escapes it like any other value. The `autoescape` argument is removed, because the only thing it could
do is return `Markup`, which would turn off escaping for URLs that may contain user data.

### Flask registration

`Spurl.__init__(app=None)` stores nothing global and calls `init_app` only when it gets an application. `init_app`
registers the global and records the extension in `app.extensions["spurl"]`. Using `add_template_global` instead of
writing to `app.jinja_env` directly means the global is set up even before the Jinja environment is first created.

### Packaging and tooling

- `pyproject.toml`: build with `hatchling`, distribution `flask-spurl`, version `0.1.0`, `requires-python = ">=3.12"`,
  and dependencies `flask>=3.1` and `urlobject>=3.0`. The PyPI description joins `README.rst` and `CHANGES.rst` with
  `hatch-fancy-pypi-readme`, a build-time dependency only, as in the owner's other projects (bashu/django-no). Wheel: `src/flask_spurl`. Sdist (`only-include`): `src/`, `AUTHORS`, `README.rst` and
  `CHANGES.rst`; hatchling adds `pyproject.toml` and the license file. No tests. The license stays Unlicense.
- Dev group: remove `django-stubs`, `django-upgrade` and `pytest-django`, and keep `coverage`, `mypy`, `pre-commit`, `pytest`,
  `pytest-sugar` and `ruff`.
- Ruff: remove the `DJ` rules, the `django` isort section and the migrations exclude. Set `known-first-party` to
  `flask_spurl`. Mypy: remove the Django plugin, the `[tool.django-stubs]` section and the migrations override. Pytest:
  drop the `[tool.pytest]` section; the default discovery finds `tests/`. Coverage: `source = ["flask_spurl"]`, without the tests omit.
- `.pre-commit-config.yaml`: replace the `django-upgrade` hook with `asottile/pyupgrade` `v3.22.0` and
  `args: [--py312-plus]`, the same block as in bashu/pong with the target matching `requires-python`. Remove
  `/migrations/` from `exclude`.
- `tox.ini`: `env_list = py{312,313,314,315}`, map `[gh]` one to one, and remove the Django `deps` and `setenv`.
  `.github/workflows/test.yml`: remove 3.11 from the matrix. `.versionflow`: update the version and the `__init__.py` path.
- README: rewrite for Flask (setup, argument list, a "Coming from django-spurl" section), with absolute links only.
  CHANGES: only flask-spurl entries, starting with `0.1.0`. The django-spurl history stays in its own repository, which
  README links to.

### Tests

The behavior tests are ported to `tests/test_builder.py` as direct `build_url(...)` calls, grouped by argument and
parametrized where only the input and the output differ. Tests of the removed Django-only features (`as var`, inner tags,
`autoescape=`, the tag syntax errors) are not ported; the new rules have their own tests. `tests/test_extension.py`
covers registration, `init_app` with two applications, `url_for` and `{% set %}` use, autoescape on and off, and the
check that values are not rendered as templates.

## Risks / Trade-offs

- [urlobject 3.0.0 may differ from 2.4.x, which the original tests were run with] → Port the tests first and run them against
  3.0.0. If results differ, decide with the owner whether to accept the new output or to work around it in the builder.
- [The output may be a `javascript:` or other unsafe URL when `base` or `scheme` comes from user input. The original
  behaved the same way] → Not filtered (see Non-Goals). README warns that only trusted values should go into `base` and
  `scheme`.
- [A list value cannot mix the order of different arguments, for example `add_query`, then `set_query`, then `add_query`
  again] → Rare. A nested `spurl(base=spurl(...))` call covers it, as shown in README.
- [Template authors coming from django-spurl lose `autoescape=False`] → In Jinja, `|safe` does this explicitly at the call
  site, and README warns about using it with user data.

## Migration Plan

This is a new distribution. The django-spurl package on PyPI is not affected, and this repository stops producing it.
There is nothing to deploy or roll back. README explains how to rewrite templates from django-spurl.

## Open Questions

None. The project URL is https://github.com/bashu/flask-spurl/.
