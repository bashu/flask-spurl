"""Flask extension that adds ``spurl`` to Jinja templates."""

from collections.abc import Mapping
from typing import Any

from flask import Flask

from jinja2 import Undefined

from .builder import build_url


def _normalize_undefined(value: Any) -> Any:
    """Replace Jinja undefined values with their rendered strings.

    Undefined and ChainableUndefined render to an empty string, DebugUndefined
    keeps its marker, and StrictUndefined raises when rendered.
    """
    if isinstance(value, Undefined):
        return str(value)

    if isinstance(value, list | tuple):
        return type(value)(_normalize_undefined(item) for item in value)

    if isinstance(value, Mapping):
        lists = getattr(value, "lists", None)

        if callable(lists):
            groups = [(name, list(items)) for name, items in lists()]
            normalized = [
                (name, [_normalize_undefined(item) for item in items])
                for name, items in groups
            ]

            if all(
                new is old
                for (_, new_items), (_, old_items) in zip(
                    normalized,
                    groups,
                    strict=True,
                )
                for new, old in zip(new_items, old_items, strict=True)
            ):
                return value

            return {
                name: items[0] if len(items) == 1 else items
                for name, items in normalized
            }

        return {name: _normalize_undefined(item) for name, item in value.items()}

    return value


def spurl(**arguments: Any) -> str:
    """Build a URL from Jinja template arguments.

    Missing template variables are treated as empty strings, like django-spurl
    resolves them before the URL builder handles an argument.
    """
    normalized = {
        name: _normalize_undefined(value) for name, value in arguments.items()
    }
    return build_url(**normalized)


class Spurl:
    """Makes ``spurl(...)`` available in the Jinja templates of a Flask app.

    Pass the app to the constructor, or call :meth:`init_app` later.
    One instance can be set up for several apps.
    """

    def __init__(self, app: Flask | None = None) -> None:
        if app is not None:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """Register ``spurl`` as a template global of ``app``."""
        app.add_template_global(spurl, name="spurl")
        app.extensions["spurl"] = self
