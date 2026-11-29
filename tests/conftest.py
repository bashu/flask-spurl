from collections.abc import Callable
from typing import Any

from flask import Flask
from flask import render_template_string

import pytest


@pytest.fixture
def make_app() -> Callable[[], Flask]:
    """Return a factory of Flask apps with an ``index`` route at ``/``."""

    def make() -> Flask:
        app = Flask(__name__)
        app.config["SECRET_KEY"] = "top-secret-value"  # noqa: S105
        app.add_url_rule("/", "index", lambda: "ok")
        return app

    return make


@pytest.fixture
def render() -> Callable[..., str]:
    """Return a function that renders a template string in a request of the given app.

    Flask autoescapes templates rendered from strings.
    """

    def render_string(app: Flask, source: str, **context: Any) -> str:
        with app.test_request_context():
            return render_template_string(source, **context)

    return render_string
