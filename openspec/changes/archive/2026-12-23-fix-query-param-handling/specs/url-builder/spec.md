# Spec Delta

## MODIFIED Requirements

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
