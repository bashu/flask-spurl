# Spec Delta

## ADDED Requirements

### Requirement: Empty and None values are equivalent

The builder SHALL treat `None` identically to an empty string for every argument, including each item of a list or tuple
value. A call with `None` SHALL produce the same result as a call with `""` in the same position.

#### Scenario: None as base gives an empty URL

- **WHEN** the builder is called with `base=None`
- **THEN** the result is `""`

#### Scenario: None in a list value is normalized per item

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `scheme=[None, "http"]`
- **THEN** the result is `http://example.com:8000/x?a=1#f`

#### Scenario: None as secure value is reported as an empty value

- **WHEN** the builder is called with `base="https://example.com"` and `secure=None`
- **THEN** `ValueError` is raised and its message contains `''`

## MODIFIED Requirements

### Requirement: Base URL

The `base` argument SHALL replace the URL built so far with the parsed value of the given URL. An empty value SHALL
produce an empty URL.

#### Scenario: Pass-through

- **WHEN** the builder is called with `base="http://www.google.com"`
- **THEN** the result is `http://www.google.com`

#### Scenario: Empty base resets the URL

- **WHEN** the builder is called with `base="https://example.com/x"`, then `base=""`
- **THEN** the result is `""`

### Requirement: Scheme

`scheme` SHALL set the scheme when its value is not empty. `scheme_from` SHALL copy the scheme of another URL and leave the
current scheme unchanged when the source URL has no scheme. For `secure`, `True`/`true`/`on` SHALL set `https`,
`False`/`false`/`off` SHALL set `http`, and any other value SHALL raise `ValueError` naming the value.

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
- **THEN** `ValueError` is raised, its message contains the given value (`''` for `None`), and no URL is returned

#### Scenario: Scheme without host

- **WHEN** the builder is called with `base="/foo/bar"` and `scheme="https"`
- **THEN** the result is `https:///foo/bar`

#### Scenario: Scheme from another URL

- **WHEN** the builder is called with `base="http://www.google.com/?a=b"` and `scheme_from="https://example.com/x/"`
- **THEN** the result is `https://www.google.com/?a=b`

#### Scenario: Empty scheme leaves URL unchanged

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `scheme=""` or `scheme=None`
- **THEN** the result is `https://example.com:8000/x?a=1#f`

#### Scenario: Source without scheme leaves scheme unchanged

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `scheme_from=""`, `scheme_from=None`
  or `scheme_from="/y"`
- **THEN** the result is `https://example.com:8000/x?a=1#f`

### Requirement: Auth

`auth` SHALL set the user name and the password from a `user:password` string. It is split at the first colon. An empty
value SHALL remove the auth component.

#### Scenario: User and password

- **WHEN** the builder is called with `base="https://www.google.com"` and `auth="user:pass"`
- **THEN** the result is `https://user:pass@www.google.com`

#### Scenario: Empty auth removes credentials

- **WHEN** the builder is called with `base="https://user:pass@example.com:8000/x?a=1#f"` and `auth=""` or `auth=None`
- **THEN** the result is `https://example.com:8000/x?a=1#f`

### Requirement: Host and port

`host` SHALL set the host name, and `host_from` SHALL copy the host name of another URL. `port` SHALL set the port from an
integer or a numeric string, and `port_from` SHALL copy the port of another URL. A port value that is not numeric SHALL
raise `ValueError`. Empty `host`, `host_from` with a hostless URL, and empty `port` SHALL leave the component unchanged.
`port_from` with a portless source URL SHALL remove the port.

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

#### Scenario: Empty host and port leave URL unchanged

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `host=""`, `host=None`, `port=""`
  or `port=None`
- **THEN** the result is `https://example.com:8000/x?a=1#f`

#### Scenario: Hostless source leaves host unchanged

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `host_from=""`, `host_from=None`
  or `host_from="/y"`
- **THEN** the result is `https://example.com:8000/x?a=1#f`

#### Scenario: Portless source removes port

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `port_from=""`, `port_from=None`
  or `port_from="/y"`
- **THEN** the result is `https://example.com/x?a=1#f`

### Requirement: Path

`path` SHALL replace the path, and `path_from` SHALL copy the path of another URL. `add_path` SHALL append segments to the
path. `add_path_from` SHALL append the path of another URL without its leading slash. An empty value for `path` or
`path_from` SHALL clear the path; an empty value for `add_path` or `add_path_from` SHALL append a trailing slash.

#### Scenario: Override path

- **WHEN** the builder is called with `base="http://www.google.com/some/path/"` and `path="/another/one/"`
- **THEN** the result is `http://www.google.com/another/one/`

#### Scenario: Add path

- **WHEN** the builder is called with `base="http://www.google.com/some/path/"` and `add_path="another/"`
- **THEN** the result is `http://www.google.com/some/path/another/`

#### Scenario: Add path from another URL

- **WHEN** the builder is called with `base="http://www.google.com/original/?a=b"` and `add_path_from="https://example.com/some/path/"`
- **THEN** the result is `http://www.google.com/original/some/path/?a=b`

#### Scenario: Empty path clears path

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `path=""`, `path=None`,
  `path_from=""` or `path_from=None`
- **THEN** the result is `https://example.com:8000?a=1#f`

#### Scenario: Empty add path appends trailing slash

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `add_path=""`, `add_path=None`,
  `add_path_from=""` or `add_path_from=None`
- **THEN** the result is `https://example.com:8000/x/?a=1#f`

### Requirement: Fragment

`fragment` SHALL set the fragment, and `fragment_from` SHALL copy the fragment of another URL. An empty value SHALL clear
the fragment.

#### Scenario: Override fragment

- **WHEN** the builder is called with `base="http://www.google.com/#old"` and `fragment="new"`
- **THEN** the result is `http://www.google.com/#new`

#### Scenario: Empty fragment clears fragment

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `fragment=""`, `fragment=None`,
  `fragment_from=""` or `fragment_from=None`
- **THEN** the result is `https://example.com:8000/x?a=1`

### Requirement: Remove query parameters

`remove_query_param` SHALL remove every value of the named parameter. When given `name=value`, it SHALL remove only that
value. `remove_query_params_except` SHALL remove every parameter whose name is not in the given space-separated list; an
empty value SHALL remove all query parameters.

#### Scenario: Remove by name

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz"` and `remove_query_param="foo"`
- **THEN** the result is `http://www.google.com/?bar=baz`

#### Scenario: Remove one value

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz&bar=foo"` and `remove_query_param="bar=foo"`
- **THEN** the result is `http://www.google.com/?foo=bar&bar=baz`

#### Scenario: Keep only listed parameters

- **WHEN** the builder is called with `base="http://www.google.com/?foo=bar&bar=baz&baz=foo"` and `remove_query_params_except="baz"`
- **THEN** the result is `http://www.google.com/?baz=foo`

#### Scenario: Empty keep-list removes all parameters

- **WHEN** the builder is called with `base="https://example.com:8000/x?a=1#f"` and `remove_query_params_except=""`
  or `remove_query_params_except=None`
- **THEN** the result is `https://example.com:8000/x#f`
