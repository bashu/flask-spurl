from collections.abc import Callable

from flask import Flask

import pytest
from jinja2 import DebugUndefined
from jinja2 import StrictUndefined
from jinja2.exceptions import UndefinedError

from flask_spurl import Spurl

MakeApp = Callable[[], Flask]
Render = Callable[..., str]


def test_setup_through_constructor(make_app: MakeApp, render: Render) -> None:
    app = make_app()

    extension = Spurl(app)

    assert app.extensions["spurl"] is extension
    assert render(app, '{{ spurl(base="http://example.com") }}') == "http://example.com"


def test_init_app_with_several_apps(make_app: MakeApp, render: Render) -> None:
    extension = Spurl()
    first_app, second_app, unregistered_app = make_app(), make_app(), make_app()

    extension.init_app(first_app)
    extension.init_app(second_app)

    for app in (first_app, second_app):
        assert (
            render(app, '{{ spurl(base="http://example.com", path="/x") }}')
            == "http://example.com/x"
        )

    assert "spurl" not in unregistered_app.extensions

    with pytest.raises(UndefinedError, match="'spurl' is undefined"):
        render(unregistered_app, '{{ spurl(base="http://example.com") }}')


def test_value_from_url_for(make_app: MakeApp, render: Render) -> None:
    app = make_app()
    Spurl(app)

    rendered = render(
        app,
        '{{ spurl(base="http://example.com/", path=url_for("index"), add_query="a=1") }}',  # noqa: E501
    )

    assert rendered == "http://example.com/?a=1"


def test_result_stored_with_set(make_app: MakeApp, render: Render) -> None:
    app = make_app()
    Spurl(app)
    source = (
        '{% set link = spurl(base=current, set_query={"page": 2}) %}Next: {{ link }}'
    )

    rendered = render(app, source, current="http://example.com/?page=1")

    assert rendered == "Next: http://example.com/?page=2"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(
            '{{ spurl(base="http://example.com", query="a=b&c=d") }}',
            "http://example.com?a=b&amp;c=d",
            id="autoescape-on",
        ),
        pytest.param(
            '{% autoescape false %}{{ spurl(base="http://example.com", query="a=b&c=d") }}{% endautoescape %}',  # noqa: E501
            "http://example.com?a=b&c=d",
            id="autoescape-off",
        ),
    ],
)
def test_output_escaped_by_environment(
    make_app: MakeApp,
    render: Render,
    source: str,
    expected: str,
) -> None:
    app = make_app()
    Spurl(app)

    assert render(app, source) == expected


@pytest.mark.parametrize(
    "user_input",
    [
        "{{ config }}",
        "{{ config.SECRET_KEY }}",
        "{% for key in config %}{{ key }}{% endfor %}",
    ],
)
def test_context_value_is_not_rendered(
    make_app: MakeApp,
    render: Render,
    user_input: str,
) -> None:
    app = make_app()
    Spurl(app)

    rendered = render(
        app,
        '{{ spurl(base="http://example.com/", path=user_input) }}',
        user_input=user_input,
    )

    assert rendered == f"http://example.com/{user_input}"


def test_undefined_secure_value_raises(make_app: MakeApp, render: Render) -> None:
    app = make_app()
    Spurl(app)

    with pytest.raises(ValueError, match="Invalid spurl secure value: ''"):
        render(app, '{{ spurl(base="https://example.com", secure=missing) }}')


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param("{{ spurl(base=missing) }}", "", id="base"),
        pytest.param(
            '{{ spurl(base="https://example.com:8000/x?a=1#f", port=missing) }}',
            "https://example.com:8000/x?a=1#f",
            id="port",
        ),
        pytest.param(
            '{{ spurl(base="/x", add_query=[missing, "a=1"]) }}',
            "/x?a=1",
            id="list-item",
        ),
        pytest.param(
            '{{ spurl(base="/x", query={"a": missing}) }}',
            "/x?a=",
            id="mapping-value",
        ),
    ],
)
def test_missing_template_variable_means_empty_value(
    make_app: MakeApp,
    render: Render,
    source: str,
    expected: str,
) -> None:
    app = make_app()
    Spurl(app)

    assert render(app, source) == expected


def test_strict_undefined_raises(make_app: MakeApp, render: Render) -> None:
    app = make_app()
    app.jinja_env.undefined = StrictUndefined
    Spurl(app)

    with pytest.raises(UndefinedError):
        render(app, "{{ spurl(base=missing) }}")


def test_debug_undefined_keeps_marker(make_app: MakeApp, render: Render) -> None:
    app = make_app()
    app.jinja_env.undefined = DebugUndefined
    Spurl(app)

    rendered = render(
        app,
        '{{ spurl(base="http://example.com/", path=missing) }}',
    )

    assert rendered == "http://example.com/{{ missing }}"
