# Spec Delta

## MODIFIED Requirements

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
