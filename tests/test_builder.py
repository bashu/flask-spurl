from urllib.parse import parse_qsl
from urllib.parse import urlsplit

import pytest
from werkzeug.datastructures import MultiDict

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


@pytest.mark.parametrize("value", ["yes", "1", "randomstring", 1])
def test_unrecognised_secure_value_raises(value: object) -> None:
    with pytest.raises(ValueError, match=rf"Invalid spurl secure value: {value!r}\."):
        build_url(base="https://example.com", secure=value)


@pytest.mark.parametrize("value", ["", None])
def test_empty_secure_value_is_reported_as_empty_string(value: object) -> None:
    with pytest.raises(ValueError, match="Invalid spurl secure value: ''\\."):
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


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=0", "query": {"self": "1"}},
            "/x?self=1",
            id="query-mapping-self-key",
        ),
        pytest.param(
            {"base": "/x?a=0", "add_query": {"self": "1"}},
            "/x?a=0&self=1",
            id="add-query-mapping-self-key",
        ),
        pytest.param(
            {"base": "/x?a=0", "set_query": {"self": "1"}},
            "/x?a=0&self=1",
            id="set-query-mapping-self-key",
        ),
        pytest.param(
            {"base": "/x?a=0", "query": {1: "x"}},
            "/x?1=x",
            id="query-mapping-non-string-key",
        ),
        pytest.param(
            {"base": "/x?a=0", "add_query": {1: "x"}},
            "/x?a=0&1=x",
            id="add-query-mapping-non-string-key",
        ),
        pytest.param(
            {"base": "/x?a=0", "set_query": {1: "x"}},
            "/x?a=0&1=x",
            id="set-query-mapping-non-string-key",
        ),
        pytest.param(
            {"base": "/x", "toggle_query": {"self": "a,b"}},
            "/x?self=a",
            id="toggle-query-mapping-self-key",
        ),
    ],
)
def test_query_mapping_keys_are_preserved(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=0", "query": {"a": ["1", "2"], "b": "3"}},
            "/x?a=1&a=2&b=3",
            id="query-repeated-values",
        ),
        pytest.param(
            {"base": "/x?a=0", "add_query": {"a": ["1", "2"], "b": "3"}},
            "/x?a=0&a=1&a=2&b=3",
            id="add-query-repeated-values",
        ),
        pytest.param(
            {"base": "/x?a=0", "set_query": {"a": ["1", "2"], "b": "3"}},
            "/x?a=1&a=2&b=3",
            id="set-query-repeated-values",
        ),
    ],
)
def test_query_mapping_repeated_values_are_preserved(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=0", "query_from": "/y?a=1&a=2&b=3"},
            "/x?a=1&a=2&b=3",
            id="query-from-repeated",
        ),
        pytest.param(
            {"base": "/x?a=0", "add_query_from": "/y?a=1&a=2&b=3"},
            "/x?a=0&a=1&a=2&b=3",
            id="add-query-from-repeated",
        ),
        pytest.param(
            {"base": "/x?a=1&c=0", "add_query_from": "/y?a=2&b=3&a=4"},
            "/x?a=1&c=0&a=2&b=3&a=4",
            id="add-query-from-repeated-keeps-existing",
        ),
        pytest.param(
            {"base": "/x?a=1&c=0", "set_query_from": "/y?a=2&b=3&a=4"},
            "/x?c=0&a=2&b=3&a=4",
            id="set-query-from-repeated-replaces",
        ),
    ],
)
def test_query_from_preserves_repeated_parameters(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=1&c=0", "add_query": "a=2&b=3&a=4"},
            "/x?a=1&c=0&a=2&b=3&a=4",
            id="add-query-repeated-string",
        ),
        pytest.param(
            {"base": "/x?a=1&c=0", "set_query": "a=2&b=3&a=4"},
            "/x?c=0&a=2&b=3&a=4",
            id="set-query-repeated-string",
        ),
    ],
)
def test_query_string_preserves_repeated_parameters(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=0", "add_query": "flag"},
            "/x?a=0&flag",
            id="add-query-flag",
        ),
        pytest.param(
            {"base": "/x?a=0", "add_query_from": "/y?flag"},
            "/x?a=0&flag",
            id="add-query-from-flag",
        ),
        pytest.param(
            {"base": "/x?a=0", "set_query": "flag"},
            "/x?a=0&flag",
            id="set-query-flag",
        ),
        pytest.param(
            {"base": "/x?a=0", "set_query_from": "/y?flag"},
            "/x?a=0&flag",
            id="set-query-from-flag",
        ),
    ],
)
def test_flag_query_parameter_is_preserved(arguments: dict, expected: str) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "/x?a=1;b=x/y", "add_query": ""},
            "/x?a=1;b=x/y",
            id="add-query-empty-string",
        ),
        pytest.param(
            {"base": "/x?a=1;b=x/y", "add_query_from": "/y"},
            "/x?a=1;b=x/y",
            id="add-query-from-empty",
        ),
        pytest.param(
            {"base": "/x?a=1;b=x/y", "set_query": ""},
            "/x?a=1;b=x/y",
            id="set-query-empty-string",
        ),
        pytest.param(
            {"base": "/x?a=1;b=x/y", "set_query_from": "/y"},
            "/x?a=1;b=x/y",
            id="set-query-from-empty",
        ),
    ],
)
def test_empty_query_input_leaves_query_unchanged(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(**arguments) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"base": "http://example.com/x?a=1", "query": None},
            "http://example.com/x",
            id="query-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "add_query": None},
            "http://example.com/x?a=1",
            id="add-query-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "set_query": None},
            "http://example.com/x?a=1",
            id="set-query-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "toggle_query": None},
            "http://example.com/x?a=1",
            id="toggle-query-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "remove_query_param": None},
            "http://example.com/x?a=1",
            id="remove-query-param-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "query_from": None},
            "http://example.com/x",
            id="query-from-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "add_query_from": None},
            "http://example.com/x?a=1",
            id="add-query-from-none",
        ),
        pytest.param(
            {"base": "http://example.com/x?a=1", "set_query_from": None},
            "http://example.com/x?a=1",
            id="set-query-from-none",
        ),
    ],
)
def test_none_query_argument_means_empty_value(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(**arguments) == expected


FULL_URL = "https://user:pass@example.com:8000/x?a=1#f"


@pytest.mark.parametrize("value", ["", None])
@pytest.mark.parametrize(
    ("argument", "expected"),
    [
        pytest.param("scheme", FULL_URL, id="scheme-unchanged"),
        pytest.param("scheme_from", FULL_URL, id="scheme-from-unchanged"),
        pytest.param("host", FULL_URL, id="host-unchanged"),
        pytest.param("host_from", FULL_URL, id="host-from-unchanged"),
        pytest.param("port", FULL_URL, id="port-unchanged"),
        pytest.param(
            "auth",
            "https://example.com:8000/x?a=1#f",
            id="auth-removed",
        ),
        pytest.param(
            "port_from",
            "https://user:pass@example.com/x?a=1#f",
            id="port-from-removed",
        ),
        pytest.param(
            "path",
            "https://user:pass@example.com:8000?a=1#f",
            id="path-cleared",
        ),
        pytest.param(
            "path_from",
            "https://user:pass@example.com:8000?a=1#f",
            id="path-from-cleared",
        ),
        pytest.param(
            "add_path",
            "https://user:pass@example.com:8000/x/?a=1#f",
            id="add-path-slash",
        ),
        pytest.param(
            "add_path_from",
            "https://user:pass@example.com:8000/x/?a=1#f",
            id="add-path-from-slash",
        ),
        pytest.param(
            "fragment",
            "https://user:pass@example.com:8000/x?a=1",
            id="fragment-cleared",
        ),
        pytest.param(
            "fragment_from",
            "https://user:pass@example.com:8000/x?a=1",
            id="fragment-from-cleared",
        ),
        pytest.param(
            "remove_query_params_except",
            "https://user:pass@example.com:8000/x#f",
            id="all-query-removed",
        ),
    ],
)
def test_empty_and_none_non_query_argument_means_empty_value(
    argument: str,
    value: object,
    expected: str,
) -> None:
    assert build_url(base=FULL_URL, **{argument: value}) == expected


@pytest.mark.parametrize("value", ["", None])
def test_empty_base_gives_empty_url(value: object) -> None:
    assert build_url(path="/x", base=value) == ""


@pytest.mark.parametrize(
    ("argument", "expected"),
    [
        pytest.param("scheme_from", FULL_URL, id="scheme-from-no-scheme"),
        pytest.param("host_from", FULL_URL, id="host-from-no-host"),
        pytest.param(
            "port_from",
            "https://user:pass@example.com/x?a=1#f",
            id="port-from-no-port",
        ),
    ],
)
def test_copy_from_url_without_component(argument: str, expected: str) -> None:
    assert build_url(base=FULL_URL, **{argument: "/y"}) == expected


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(
            {"scheme": [None, "http"]},
            "http://user:pass@example.com:8000/x?a=1#f",
            id="scheme-list",
        ),
        pytest.param(
            {"add_path": [None, "a"]},
            "https://user:pass@example.com:8000/x/a?a=1#f",
            id="add-path-list",
        ),
    ],
)
def test_none_item_in_list_argument_means_empty_value(
    arguments: dict,
    expected: str,
) -> None:
    assert build_url(base=FULL_URL, **arguments) == expected


@pytest.mark.parametrize(
    ("argument", "base", "expected"),
    [
        pytest.param("query", "/x?a=0", "/x?a=1&a=2&b=3", id="query"),
        pytest.param(
            "add_query",
            "/x?a=0",
            "/x?a=0&a=1&a=2&b=3",
            id="add-query",
        ),
        pytest.param(
            "set_query",
            "/x?a=0&c=4",
            "/x?c=4&a=1&a=2&b=3",
            id="set-query",
        ),
    ],
)
def test_multidict_query_values_are_preserved(
    argument: str,
    base: str,
    expected: str,
) -> None:
    value = MultiDict([("a", "1"), ("a", "2"), ("b", "3")])

    assert build_url(base=base, **{argument: value}) == expected


def test_multidict_toggle_query_uses_last_value() -> None:
    value = MultiDict([("a", "1,second"), ("a", "x,y")])

    assert build_url(base="/x?a=1", toggle_query=value) == "/x?a=x"
