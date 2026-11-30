from urllib.parse import parse_qsl
from urllib.parse import urlsplit

import pytest

from flask_spurl import build_url
from flask_spurl.builder import convert_to_boolean

GOOGLE = "http://www.google.com"
OTHER_URL = "https://example.com:8888/some/path/?foo=bar&bar=foo#newfragment"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (True, True),
        (False, False),
        ("True", True),
        ("true", True),
        ("On", True),
        ("on", True),
        ("False", False),
        ("off", False),
        ("OFF", False),
    ],
)
def test_convert_to_boolean(value: object, expected: bool) -> None:  # noqa: FBT001
    assert convert_to_boolean(value) is expected


@pytest.mark.parametrize("value", ["yes", "1", "randomstring", None, 1])
def test_unrecognised_secure_value_raises(value: object) -> None:
    with pytest.raises(ValueError, match=rf"Invalid secure value: {value!r}\."):
        build_url(base="https://example.com", secure=value)


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param({"base": GOOGLE}, GOOGLE, id="passthrough"),
        pytest.param(
            {"base": "http://example.com/?a=1", "query": "b=2"},
            "http://example.com/?b=2",
            id="later-overrides",
        ),
        pytest.param(
            {"path": "/old/", "base": "http://example.com/new/"},
            "http://example.com/new/",
            id="base-replaces",
        ),
        pytest.param({"path": "/some/path/"}, "/some/path/", id="path-only-no-scheme"),
        pytest.param(
            {"path": "/some/path/", "host": "www.google.com"},
            "http://www.google.com/some/path/",
            id="host-gets-http",
        ),
        pytest.param(
            {
                "scheme": "http",
                "host": "www.google.com",
                "path": "/some/path/",
                "port": "8080",
                "fragment": "frag",
            },
            "http://www.google.com:8080/some/path/#frag",
            id="complete-url",
        ),
        pytest.param(
            {"base": "https://www.google.com", "auth": "user:pass"},
            "https://user:pass@www.google.com",
            id="auth",
        ),
        pytest.param(
            {
                "base": build_url(
                    base="http://example.com/?x=0",
                    add_query="a=1",
                    set_query="b=2",
                ),
                "add_query": "c=3",
            },
            "http://example.com/?x=0&a=1&b=2&c=3",
            id="nested-call",
        ),
    ],
)
def test_base_order_and_defaults(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": GOOGLE, "secure": "True"},
            "https://www.google.com",
            id="secure-string",
        ),
        pytest.param(
            {"base": GOOGLE, "secure": True},
            "https://www.google.com",
            id="secure-bool",
        ),
        pytest.param(
            {"base": "https://www.google.com", "secure": "False"},
            GOOGLE,
            id="insecure-string",
        ),
        pytest.param(
            {"base": "https://www.google.com", "secure": False},
            GOOGLE,
            id="insecure-bool",
        ),
        pytest.param(
            {"base": "https://www.google.com", "secure": "OFF"},
            GOOGLE,
            id="insecure-off",
        ),
        pytest.param(
            {"base": "http://google.com", "scheme": "ftp"},
            "ftp://google.com",
            id="scheme",
        ),
        pytest.param(
            {"base": "/foo/bar", "scheme": "https"},
            "https:///foo/bar",
            id="scheme-without-host",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/?bla=bla&foo=bar",
                "scheme_from": OTHER_URL,
            },
            "https://www.google.com/?bla=bla&foo=bar",
            id="scheme-from",
        ),
    ],
)
def test_scheme(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "http://www.google.com/some/path/", "host": "www.example.com"},
            "http://www.example.com/some/path/",
            id="host",
        ),
        pytest.param(
            {"base": "http://www.google.com/?bla=bla&foo=bar", "host_from": OTHER_URL},
            "http://example.com/?bla=bla&foo=bar",
            id="host-from",
        ),
        pytest.param(
            {"base": "http://www.google.com:80", "port": "8080"},
            "http://www.google.com:8080",
            id="port-string",
        ),
        pytest.param(
            {"base": "http://www.google.com", "port": 8080},
            "http://www.google.com:8080",
            id="port-int",
        ),
        pytest.param(
            {
                "base": "http://www.google.com:8000/?bla=bla&foo=bar",
                "port_from": OTHER_URL,
            },
            "http://www.google.com:8888/?bla=bla&foo=bar",
            id="port-from",
        ),
    ],
)
def test_host_and_port(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


def test_non_numeric_port_raises() -> None:
    with pytest.raises(ValueError, match="invalid literal for int"):
        build_url(base="http://example.com", port="http")


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {
                "base": "http://www.google.com/some/path/",
                "path": "/another/different/one/",
            },
            "http://www.google.com/another/different/one/",
            id="path",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/original/?bla=bla&foo=bar",
                "path_from": OTHER_URL,
            },
            "http://www.google.com/some/path/?bla=bla&foo=bar",
            id="path-from",
        ),
        pytest.param(
            {"base": "http://www.google.com/some/path/", "add_path": "another/"},
            "http://www.google.com/some/path/another/",
            id="add-path",
        ),
        pytest.param(
            {"base": "http://www.google.com/", "add_path": ["some", "another/"]},
            "http://www.google.com/some/another/",
            id="add-path-list",
        ),
        pytest.param(
            {
                "base": "http://cdn.example.com",
                "add_path": ("javascript", "lib", "jquery.js"),
            },
            "http://cdn.example.com/javascript/lib/jquery.js",
            id="add-path-tuple",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/original/?bla=bla&foo=bar",
                "add_path_from": OTHER_URL,
            },
            "http://www.google.com/original/some/path/?bla=bla&foo=bar",
            id="add-path-from",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/#somefragment",
                "fragment": "someotherfragment",
            },
            "http://www.google.com/#someotherfragment",
            id="fragment",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/?bla=bla&foo=bar#fragment",
                "fragment_from": OTHER_URL,
            },
            "http://www.google.com/?bla=bla&foo=bar#newfragment",
            id="fragment-from",
        ),
    ],
)
def test_path_and_fragment(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {
                "base": "http://www.google.com?something=somethingelse",
                "query": "foo=bar&bar=foo",
            },
            "http://www.google.com?foo=bar&bar=foo",
            id="query-replaces",
        ),
        pytest.param(
            {"base": "http://www.google.com/", "query_from": OTHER_URL},
            "http://www.google.com/?foo=bar&bar=foo",
            id="query-from",
        ),
        pytest.param(
            {"base": GOOGLE, "query": "a=b", "add_query": "c=d"},
            "http://www.google.com?a=b&c=d",
            id="not-html-escaped",
        ),
        pytest.param(
            {"base": "http://www.google.com/", "add_query": ["foo=bar", "bar=baz"]},
            "http://www.google.com/?foo=bar&bar=baz",
            id="add-query-list",
        ),
        pytest.param(
            {"base": "http://www.google.com/?foo=bar", "add_query": "bar=baz"},
            "http://www.google.com/?foo=bar&bar=baz",
            id="add-query",
        ),
        pytest.param(
            {"base": "http://www.google.com/?foo=bar", "add_query": "bar="},
            "http://www.google.com/?foo=bar&bar=",
            id="add-query-empty-value",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/?foo=test",
                "set_query": ["foo=bar", "bar=baz"],
            },
            "http://www.google.com/?foo=bar&bar=baz",
            id="set-query-list",
        ),
        pytest.param(
            {"base": "http://www.google.com/?foo=bar", "set_query": "foo=baz"},
            "http://www.google.com/?foo=baz",
            id="set-query",
        ),
        pytest.param(
            {"base": "http://www.google.com/?foo=bar", "set_query": "bar="},
            "http://www.google.com/?foo=bar&bar=",
            id="set-query-empty-value",
        ),
    ],
)
def test_query_exact(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected_prefix", "expected_params"),
    [
        pytest.param(
            {"base": GOOGLE, "query": {"foo": "bar", "bar": "foo"}},
            GOOGLE,
            [("bar", "foo"), ("foo", "bar")],
            id="query-dict",
        ),
        pytest.param(
            {
                "base": "http://www.google.com?something=somethingelse",
                "add_query": "foo=bar&bar=foo",
            },
            "http://www.google.com?something=somethingelse&",
            [("bar", "foo"), ("foo", "bar"), ("something", "somethingelse")],
            id="add-query-string",
        ),
        pytest.param(
            {
                "base": "http://www.google.com?something=somethingelse",
                "add_query": {"foo": "bar", "bar": "foo"},
            },
            "http://www.google.com?something=somethingelse&",
            [("bar", "foo"), ("foo", "bar"), ("something", "somethingelse")],
            id="add-query-dict",
        ),
        pytest.param(
            {
                "base": "http://www.google.com/?bla=bla&flub=flub",
                "add_query_from": OTHER_URL,
            },
            "http://www.google.com/?bla=bla&flub=flub&",
            [("bar", "foo"), ("bla", "bla"), ("flub", "flub"), ("foo", "bar")],
            id="add-query-from",
        ),
        pytest.param(
            {
                "base": "http://www.google.com?something=somethingelse",
                "set_query": "something=foo&somethingelse=bar",
            },
            GOOGLE,
            [("something", "foo"), ("somethingelse", "bar")],
            id="set-query-string",
        ),
        pytest.param(
            {
                "base": "http://www.google.com?something=somethingelse",
                "set_query": {"something": "foo", "other": "bar"},
            },
            GOOGLE,
            [("other", "bar"), ("something", "foo")],
            id="set-query-dict",
        ),
        pytest.param(
            {
                "base": "http://www.google.com?bla=bla&foo=something",
                "set_query_from": "http://example.com/p?foo=bar&bar=foo",
            },
            GOOGLE,
            [("bar", "foo"), ("bla", "bla"), ("foo", "bar")],
            id="set-query-from",
        ),
    ],
)
def test_query_unordered(
    arguments: dict,
    expected_prefix: str,
    expected_params: list[tuple[str, str]],
) -> None:
    result = build_url(**arguments)

    assert result.startswith(expected_prefix)
    assert (
        sorted(parse_qsl(urlsplit(result).query, keep_blank_values=True))
        == expected_params
    )


@pytest.mark.parametrize(
    ("base", "toggle", "expected"),
    [
        pytest.param(
            "/?foo=bar",
            "bar=first,second",
            "/?foo=bar&bar=first",
            id="missing-gets-first",
        ),
        pytest.param(
            "/?foo=bar&bar=first",
            "bar=first,second",
            "/?foo=bar&bar=second",
            id="first-to-second",
        ),
        pytest.param(
            "/?foo=bar&bar=second",
            "bar=first,second",
            "/?foo=bar&bar=first",
            id="second-to-first",
        ),
        pytest.param(
            "/?foo=bar&bar=first",
            {"bar": ("first", "second")},
            "/?foo=bar&bar=second",
            id="dict-first",
        ),
        pytest.param(
            "/?foo=bar&bar=second",
            {"bar": ("first", "second")},
            "/?foo=bar&bar=first",
            id="dict-second",
        ),
        pytest.param(
            "/?foo=bar&bar=javascript",
            {"bar": ("java", "javascript")},
            "/?foo=bar&bar=java",
            id="no-partial",
        ),
    ],
)
def test_toggle_query(base: str, toggle: str | dict, expected: str) -> None:
    assert build_url(base=GOOGLE + base, toggle_query=toggle) == GOOGLE + expected


@pytest.mark.parametrize(
    ("base", "arguments", "expected"),
    [
        pytest.param(
            "/?foo=bar&bar=baz",
            {"remove_query_param": "foo"},
            "/?bar=baz",
            id="by-name",
        ),
        pytest.param(
            "/?foo=bar&bar=baz",
            {"remove_query_param": ["foo", "bar"]},
            "/",
            id="several-names",
        ),
        pytest.param(
            "/?foo=bar&bar=baz&bar=foo",
            {"remove_query_param": "bar=foo"},
            "/?foo=bar&bar=baz",
            id="one-value",
        ),
        pytest.param(
            "/?foo=bar&bar=baz&bar=foo&foo=baz",
            {"remove_query_param": ["bar=foo", "foo=baz"]},
            "/?foo=bar&bar=baz",
            id="several-values",
        ),
        pytest.param(
            "/?foo=bar&bar=baz&baz=foo",
            {"remove_query_params_except": "baz"},
            "/?baz=foo",
            id="keep-only-listed",
        ),
    ],
)
def test_remove_query(base: str, arguments: dict, expected: str) -> None:
    assert build_url(base=GOOGLE + base, **arguments) == GOOGLE + expected


def test_values_are_not_rendered_as_templates() -> None:
    result = build_url(
        base="http://example.com/",
        query="next={{ config }}&prev={% debug %}",
    )

    assert dict(parse_qsl(urlsplit(result).query)) == {
        "next": "{{ config }}",
        "prev": "{% debug %}",
    }


def test_no_arguments_raises() -> None:
    with pytest.raises(TypeError, match="at least one argument"):
        build_url()


@pytest.mark.parametrize("name", ["hots", "autoescape"])
def test_unknown_argument_raises(name: str) -> None:
    with pytest.raises(TypeError, match=f"Unsupported spurl arguments: {name}"):
        build_url(base="http://example.com", **{name: "value"})
