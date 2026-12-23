# url-builder Specification

## Purpose

Builds a URL string from ordered keyword arguments: it parses a base URL, or starts from an empty one, and changes its
scheme, auth, host, port, path, query and fragment. The argument names and their meaning follow django-spurl.

## Requirements

### Requirement: Arguments are applied in call order

The builder SHALL start from an empty URL and apply each keyword argument in the order it was passed. Each argument
changes the result of the ones before it.

#### Scenario: Later argument overrides earlier one

- **WHEN** the builder is called with `base="http://example.com/?a=1"` and then `query="b=2"`
- **THEN** the result is `http://example.com/?b=2`

#### Scenario: Base given after a component replaces the URL

- **WHEN** the builder is called with `path="/old/"` and then `base="http://example.com/new/"`
- **THEN** the result is `http://example.com/new/`

### Requirement: A list value repeats the argument

When an argument value is a list or tuple, the builder SHALL apply that argument once for each item, in order. This is how
a keyword is given more than once, which a Python call does not allow.

#### Scenario: Several path segments

- **WHEN** the builder is called with `base="http://cdn.example.com"` and `add_path=["javascript", "lib", "jquery.js"]`
- **THEN** the result is `http://cdn.example.com/javascript/lib/jquery.js`

#### Scenario: Several removals

- **WHEN** the builder is called with `base="http://example.com/?foo=bar&bar=baz"` and `remove_query_param=["foo", "bar"]`
- **THEN** the result is `http://example.com/`

### Requirement: Invalid calls are rejected

The builder SHALL raise `TypeError` when it is called with no arguments or with an argument name it does not support.
The error message SHALL name the unsupported argument.

#### Scenario: No arguments

- **WHEN** the builder is called without arguments
- **THEN** `TypeError` is raised with a message saying that at least one argument is required

#### Scenario: Unknown argument

- **WHEN** the builder is called with `base="http://example.com"` and `hots="example.org"`
- **THEN** `TypeError` is raised and its message contains `hots`

### Requirement: Argument values are never evaluated as templates

The builder SHALL use string values exactly as given and SHALL NOT render or evaluate template syntax in them.

#### Scenario: Template syntax in a value stays literal

- **WHEN** the builder is called with `base="http://example.com/"` and `query="next={{ config }}"`
- **THEN** the `next` parameter of the result, once decoded, is the literal string `{{ config }}`, and nothing is evaluated

### Requirement: Base URL

The `base` argument SHALL replace the URL built so far with the parsed value of the given URL.

#### Scenario: Pass-through

- **WHEN** the builder is called with `base="http://www.google.com"`
- **THEN** the result is `http://www.google.com`

### Requirement: Scheme

`scheme` SHALL set the scheme. `secure` SHALL set the scheme to `https` when its value is `True` or a string that matches
`true` or `on` in any case, and to `http` when its value is `False` or a string that matches `false` or `off` in any case.
Any other `secure` value SHALL raise `ValueError` with a message that names the value. `scheme_from` SHALL copy the scheme
of another URL.

#### Scenario: Secure from string

- **WHEN** the builder is called with `base="http://example.com"` and `secure="True"`
- **THEN** the result is `https://example.com`

#### Scenario: Insecure from boolean

- **WHEN** the builder is called with `base="https://example.com"` and `secure=False`
- **THEN** the result is `http://example.com`

#### Scenario: Insecure from string

- **WHEN** the builder is called with `base="https://example.com"` and `secure="OFF"`
- **THEN** the result is `http://example.com`

#### Scenario: Unrecognised secure value

- **WHEN** the builder is called with `base="https://example.com"` and `secure="yes"`, `secure="1"` or `secure=None`
- **THEN** `ValueError` is raised, its message contains the given value, and no URL is returned

#### Scenario: Scheme without host

- **WHEN** the builder is called with `base="/foo/bar"` and `scheme="https"`
- **THEN** the result is `https:///foo/bar`

#### Scenario: Scheme from another URL

- **WHEN** the builder is called with `base="http://www.google.com/?a=b"` and `scheme_from="https://example.com/x/"`
- **THEN** the result is `https://www.google.com/?a=b`

### Requirement: Default scheme for a host

When the final URL has a host but no scheme, the builder SHALL set the scheme to `http`. A URL without a host SHALL be
left without a scheme.

#### Scenario: Host without scheme

- **WHEN** the builder is called with `path="/some/path/"` and `host="www.google.com"`
- **THEN** the result is `http://www.google.com/some/path/`

#### Scenario: Path only

- **WHEN** the builder is called with `path="/some/path/"`
- **THEN** the result is `/some/path/`

### Requirement: Auth

`auth` SHALL set the user name and the password from a `user:password` string. It is split at the first colon.

#### Scenario: User and password

- **WHEN** the builder is called with `base="https://www.google.com"` and `auth="user:pass"`
- **THEN** the result is `https://user:pass@www.google.com`

### Requirement: Host and port

`host` SHALL set the host name, and `host_from` SHALL copy the host name of another URL. `port` SHALL set the port from an
integer or a numeric string, and `port_from` SHALL copy the port of another URL. A port value that is not numeric SHALL
raise `ValueError`.

#### Scenario: Override host

- **WHEN** the builder is called with `base="http://www.google.com/some/path/"` and `host="www.example.com"`
- **THEN** the result is `http://www.example.com/some/path/`

#### Scenario: Override port

- **WHEN** the builder is called with `base="http://www.google.com:80"` and `port="8080"`
- **THEN** the result is `http://www.google.com:8080`

#### Scenario: Port from another URL

- **WHEN** the builder is called with `base="http://www.google.com:8000/?a=b"` and `port_from="https://example.com:8888/"`
- **THEN** the result is `http://www.google.com:8888/?a=b`

#### Scenario: Non-numeric port

- **WHEN** the builder is called with `base="http://example.com"` and `port="http"`
- **THEN** `ValueError` is raised

### Requirement: Path

`path` SHALL replace the path, and `path_from` SHALL copy the path of another URL. `add_path` SHALL append segments to the
path. `add_path_from` SHALL append the path of another URL without its leading slash.

#### Scenario: Override path

- **WHEN** the builder is called with `base="http://www.google.com/some/path/"` and `path="/another/one/"`
- **THEN** the result is `http://www.google.com/another/one/`

#### Scenario: Add path

- **WHEN** the builder is called with `base="http://www.google.com/some/path/"` and `add_path="another/"`
- **THEN** the result is `http://www.google.com/some/path/another/`

#### Scenario: Add path from another URL

- **WHEN** the builder is called with `base="http://www.google.com/original/?a=b"` and `add_path_from="https://example.com/some/path/"`
- **THEN** the result is `http://www.google.com/original/some/path/?a=b`

### Requirement: Fragment

`fragment` SHALL set the fragment, and `fragment_from` SHALL copy the fragment of another URL.

#### Scenario: Override fragment

- **WHEN** the builder is called with `base="http://www.google.com/#old"` and `fragment="new"`
- **THEN** the result is `http://www.google.com/#new`

### Requirement: Replace query

`query` SHALL replace the whole query with the given query string or dict. `query_from` SHALL replace it with the query of
another URL. When the value is a mapping, the builder SHALL preserve repeated values and SHALL accept any valid parameter name,
including names that collide with Python argument names. An empty query string or an empty source URL query SHALL leave the
result with no query parameters from that operation.

#### Scenario: Query from string

- **WHEN** the builder is called with `base="http://www.google.com?something=else"` and `query="foo=bar&bar=foo"`
- **THEN** the result is `http://www.google.com?foo=bar&bar=foo`

#### Scenario: Query from dict

- **WHEN** the builder is called with `base="http://www.google.com"` and `query={"foo": "bar", "bar": "foo"}`
- **THEN** the query of the result contains `foo=bar` and `bar=foo` and nothing else

#### Scenario: Query from another URL

- **WHEN** the builder is called with `base="http://www.google.com/"` and `query_from="http://example.com/p/?foo=bar&bar=foo"`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=foo`

#### Scenario: Repeated parameters from mapping are preserved

- **WHEN** the builder is called with `base="/x?a=0"` and `query` is a mapping that contains repeated values `a=1`, `a=2` and `b=3`
- **THEN** the result query contains `a=1`, `a=2` and `b=3` and does not contain `a=0`

#### Scenario: Mapping key named self is accepted

- **WHEN** the builder is called with `base="/x?a=0"` and `query={"self": "1"}`
- **THEN** the result is `/x?self=1`

### Requirement: Add query parameters

`add_query` SHALL append the parameters from a query string or dict and keep the parameters that are already there,
including repeated ones. `add_query_from` SHALL append the query parameters of another URL. When the value is a mapping,
the builder SHALL preserve repeated values and SHALL accept any valid parameter name, including names that collide with
Python argument names and non-string keys. An empty query string or a source URL with no query parameters SHALL leave the
existing query unchanged.

#### Scenario: Add to an existing query

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar"` and `add_query="bar=baz"`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=baz`

#### Scenario: Empty value kept

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar"` and `add_query="bar="`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=`

#### Scenario: Repeated parameters from string are preserved

- **WHEN** the builder is called with `base="/x?a=1&c=0"` and `add_query="a=2&b=3&a=4"`
- **THEN** the result query contains `a=1`, `c=0`, `a=2`, `b=3` and `a=4`

#### Scenario: Flag parameter is preserved

- **WHEN** the builder is called with `base="/x?a=0"` and `add_query="flag"`
- **THEN** the result query contains `a=0` and `flag`

#### Scenario: Empty input leaves query unchanged

- **WHEN** the builder is called with `base="/x?a=1"` and `add_query=""`
- **THEN** the result is `/x?a=1`

#### Scenario: Mapping key named self is accepted

- **WHEN** the builder is called with `base="/x?a=0"` and `add_query={"self": "1"}`
- **THEN** the result query contains `a=0` and `self=1`

### Requirement: Set query parameters

`set_query` SHALL set each given parameter from a query string or dict. It replaces all existing values of that parameter
and keeps the other parameters. When the value contains repeated parameters with the same name, all given values for that
name SHALL replace the previous values for that name. `set_query_from` SHALL do the same with the query of another URL.
When the value is a mapping, the builder SHALL preserve repeated values and SHALL accept any valid parameter name,
including names that collide with Python argument names and non-string keys. An empty query string or a source URL with no
query parameters SHALL leave the existing query unchanged.

#### Scenario: Replace one parameter

- **WHEN** the builder is called with `base="http://www.google.com/?foo=test"` and `set_query=["foo=bar", "bar=baz"]`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=baz`

#### Scenario: Set from another URL

- **WHEN** the builder is called with `base="http://www.google.com?bla=bla&foo=something"` and `set_query_from="http://example.com/p?foo=bar&bar=foo"`
- **THEN** the query of the result contains `bla=bla`, `foo=bar` and `bar=foo`, and does not contain `foo=something`

#### Scenario: Repeated replacement values are preserved

- **WHEN** the builder is called with `base="/x?a=1&c=0"` and `set_query="a=2&b=3&a=4"`
- **THEN** the result query contains `c=0`, `a=2`, `b=3` and `a=4` and does not contain `a=1`

#### Scenario: Empty input leaves query unchanged

- **WHEN** the builder is called with `base="/x?a=1"` and `set_query=""`
- **THEN** the result is `/x?a=1`

#### Scenario: Mapping key named self is accepted

- **WHEN** the builder is called with `base="/x?a=0"` and `set_query={"self": "1"}`
- **THEN** the result query contains `a=0` and `self=1`

### Requirement: Toggle query parameter

`toggle_query` SHALL take a query string or dict that maps each parameter to two values: a `first,second` string or a
pair. When the current value of the parameter equals the first value, the builder SHALL set it to the second value.
Otherwise, including when the parameter is missing, it SHALL set it to the first value. Values are compared exactly.
When the value is a mapping, the builder SHALL accept any valid parameter name, including names that collide with Python
argument names.

#### Scenario: Missing parameter gets first value

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar"` and `toggle_query="bar=first,second"`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=first`

#### Scenario: First value switches to second

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=first"` and `toggle_query={"bar": ("first", "second")}`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=second`

#### Scenario: Partial match is not a match

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=javascript"` and `toggle_query={"bar": ("java", "javascript")}`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=java`

#### Scenario: Mapping key named self is accepted

- **WHEN** the builder is called with `base="/x"` and `toggle_query={"self": "a,b"}`
- **THEN** the result query contains `self=a`

### Requirement: Remove query parameters

`remove_query_param` SHALL remove every value of the named parameter. When given `name=value`, it SHALL remove only that
value. `remove_query_params_except` SHALL remove every parameter whose name is not in the given space-separated list.

#### Scenario: Remove by name

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz"` and `remove_query_param="foo"`
- **THEN** the result is `http://www.google.com/?bar=baz`

#### Scenario: Remove one value

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz&bar=foo"` and `remove_query_param="bar=foo"`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=baz`

#### Scenario: Keep only listed parameters

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz&baz=foo"` and `remove_query_params_except="baz"`
- **THEN** the result is `http://www.google.com/?baz=foo`

### Requirement: Result is an unescaped string

The builder SHALL return the URL as a plain string without HTML escaping. Escaping is left to the caller.

#### Scenario: Ampersands are not escaped

- **WHEN** the builder is called with `base="http://www.google.com"`, `query="a=b"` and `add_query="c=d"`
- **THEN** the result is `http://www.google.com?a=b&c=d`
