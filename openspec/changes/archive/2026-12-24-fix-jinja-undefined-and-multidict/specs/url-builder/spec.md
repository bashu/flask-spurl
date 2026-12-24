# Spec Delta

## ADDED Requirements

### Requirement: Multidict query values are preserved

A query mapping that carries repeated keys through `lists()`, such as a Werkzeug `MultiDict` or a Django `QueryDict`, SHALL
be treated like any other mapping with repeated values. `query`, `add_query` and `set_query` SHALL preserve every value of
a repeated name and their order. `toggle_query` SHALL use the last value of each name.

#### Scenario: Multidict replaces the query

- **WHEN** the builder is called with `base="/x?a=0"` and `query` is a multidict with `a=1`, `a=2` and `b=3`
- **THEN** the result is `/x?a=1&a=2&b=3`

#### Scenario: Multidict adds to the query

- **WHEN** the builder is called with `base="/x?a=0"` and `add_query` is a multidict with `a=1`, `a=2` and `b=3`
- **THEN** the result is `/x?a=0&a=1&a=2&b=3`

#### Scenario: Multidict sets query parameters

- **WHEN** the builder is called with `base="/x?a=0&c=4"` and `set_query` is a multidict with `a=1`, `a=2` and `b=3`
- **THEN** the result is `/x?c=4&a=1&a=2&b=3`

#### Scenario: Multidict toggle uses the last value of a name

- **WHEN** the builder is called with `base="/x?a=1"` and `toggle_query` is a multidict with `a=1,second` followed by `a=x,y`
- **THEN** the result is `/x?a=x`

## MODIFIED Requirements

### Requirement: Scheme

`scheme` SHALL set the scheme when its value is not empty. `scheme_from` SHALL copy the scheme of another URL and leave the
current scheme unchanged when the source URL has no scheme. For `secure`, `True`/`true`/`on` SHALL set `https`,
`False`/`false`/`off` SHALL set `http`, and any other value SHALL raise `ValueError` with a message beginning
`Invalid spurl secure value:` and naming the value.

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
- **THEN** `ValueError` is raised, its message starts with `Invalid spurl secure value:` and contains the given value
  (`''` for `None`), and no URL is returned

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
