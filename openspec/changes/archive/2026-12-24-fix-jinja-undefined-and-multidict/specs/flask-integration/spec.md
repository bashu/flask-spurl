# Spec Delta

## ADDED Requirements

### Requirement: Missing template variables are empty strings

In templates, `spurl` SHALL treat an undefined Jinja value that renders as an empty string, such as the default
`Undefined` or `ChainableUndefined`, the same as `""` for every argument, including items of a list or tuple and values
inside a mapping. `DebugUndefined` SHALL keep its marker string, and `StrictUndefined` SHALL still raise `UndefinedError`.

#### Scenario: Missing base gives an empty URL

- **WHEN** a template renders `{{ spurl(base=missing) }}` with the default undefined type
- **THEN** the output is empty

#### Scenario: Missing value for another argument behaves like an empty string

- **WHEN** a template renders `{{ spurl(base="https://example.com:8000/x?a=1#f", port=missing) }}` with the default
  undefined type
- **THEN** the output is `https://example.com:8000/x?a=1#f`

#### Scenario: Missing value inside a list or mapping behaves like an empty string

- **WHEN** a template renders `{{ spurl(base="/x", add_query=[missing, "a=1"]) }}` and
  `{{ spurl(base="/x", query={"a": missing}) }}` with the default undefined type
- **THEN** the outputs are `/x?a=1` and `/x?a=`

#### Scenario: StrictUndefined still raises

- **WHEN** the application sets `jinja_env.undefined = StrictUndefined` and a template renders `{{ spurl(base=missing) }}`
- **THEN** rendering raises `UndefinedError`

#### Scenario: DebugUndefined keeps its marker

- **WHEN** the application sets `jinja_env.undefined = DebugUndefined` and a template renders
  `{{ spurl(base="http://example.com/", path=missing) }}`
- **THEN** the output contains the `{{ missing }}` marker
