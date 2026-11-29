# Tasks

## 1. Packaging and tooling

- [x] 1.1 Rewrite `pyproject.toml` for hatchling as described in design.md (Packaging and tooling): name `flask-spurl`, version `0.1.0`, Python >=3.12, deps `flask>=3.1` and `urlobject>=3.0`, Flask classifiers instead of Django ones, `project.urls` pointing to https://github.com/bashu/flask-spurl/, cleaned dev group, and ruff, mypy, pytest and coverage settings without Django. Verify that `uv sync --group dev` succeeds and `uv pip list` shows no `django*` packages.
- [x] 1.2 Replace the `django-upgrade` hook in `.pre-commit-config.yaml` with `asottile/pyupgrade` `v3.22.0` and `args: [--py312-plus]`, and remove `/migrations/` from `exclude`. Verify that `pre-commit validate-config` passes. Do not run the hooks themselves.
- [x] 1.3 Rewrite `tox.ini` for `py{312,313,314,315}` without Django factors or settings, remove 3.11 from `.github/workflows/test.yml`, and point `.versionflow` at `src/flask_spurl/__init__.py` and version `0.1.0`. Verify that `tox -l` lists exactly the four environments.
- [x] 1.4 Remove the top-level `spurl/` (templatetags, models, tests, settings, urls) and create `src/flask_spurl/__init__.py` with `__version__ = "0.1.0"`. Verify that `git status` shows no top-level `spurl/` and `python -c "import flask_spurl"` works in the synced environment.

## 2. URL builder

- [x] 2.1 Implement `src/flask_spurl/builder.py`: `convert_to_boolean`, and `URLBuilder` with the `handle_*` methods ported from the original without `prepare_value` or template rendering, strict argument dispatch (`TypeError` for no arguments and for unknown ones), list or tuple values applied once per item, and the default `http` scheme for a host. Add `build_url(**kwargs) -> str` and re-export it from `__init__.py`. Annotate everything and add docstrings to the public items. Verify with task 2.2.
- [x] 2.2 Port the behavior tests to `tests/test_builder.py` as direct `build_url(...)` calls, grouped by argument and parametrized, and cover every scenario in `specs/url-builder/spec.md`, including `TypeError` (with `match=`), the non-numeric port `ValueError`, and the literal `{{ config }}` value. Do not port tests of Django-only features. Verify that `ma tests` passes on urlobject 3.0.0. If any original expected output differs, stop and report the difference to the owner before changing the expected output.

## 3. Flask integration

- [x] 3.1 Implement `src/flask_spurl/extension.py`: `Spurl(app=None)` and `init_app(app)` register `build_url` as the `spurl` template global and record the extension in `app.extensions["spurl"]`, with no side effects on import or on construction without an app. Re-export `Spurl` from `__init__.py`. Verify with task 3.2.
- [x] 3.2 Add `tests/conftest.py` (an app fixture with an `index` route and a callable fixture that renders a template string) and `tests/test_extension.py`, covering every scenario in `specs/flask-integration/spec.md`: constructor setup, `init_app` with two apps, an unregistered app, `url_for`, `{% set %}`, autoescape on and off, and the context value with template syntax. Verify that `ma tests` passes.

## 4. Documentation

- [x] 4.1 Rewrite `README.rst` for Flask: what it does, installation, `Spurl(app)` setup, the argument reference adapted from the current README with Jinja examples, list values for repeated arguments, nested calls, a "Coming from django-spurl" section (`as`, `{\% %\}`, `autoescape`, unknown arguments), the warning about untrusted `base` and `scheme` and about `|safe`. Use absolute links only and remove the Django badges. Verify that `python -m docutils README.rst /dev/null --halt=warning` (from `uvx --from docutils`) reports no errors, and that every Jinja example in it is also covered by a test from groups 2–3.
- [x] 4.2 Add a `0.1.0` entry to `CHANGES.rst` (port to Flask, breaking changes, the template injection fix) without the django-spurl history (README links to django-spurl). Update the header text of `AUTHORS` if it mentions Django. Verify that docutils accepts `CHANGES.rst` with the same command as 4.1.

## 5. Integration checks

- [x] 5.1 Run `uv build` and list the archive contents. Verify that the wheel contains only `flask_spurl/` and the metadata with the license, that the sdist contains `src/`, `pyproject.toml`, `README.rst`, `CHANGES.rst`, `UNLICENSE` and `AUTHORS` and no `tests/`, that the metadata lists only `flask` and `urlobject` as dependencies, and that the description is README followed by CHANGES.
- [x] 5.2 Run `tox` for the interpreters available locally and report which environments ran and which were skipped.

## Workflow follow-up

- Archive the change after review.
