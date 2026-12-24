# flask-integration Specification

## Purpose

Makes the URL builder available as the `spurl` function in the Jinja templates of a Flask application, with the usual
Flask extension setup and with output escaped by the application's own settings.

## Requirements

### Requirement: Extension registers the template function

The extension SHALL make `spurl` available as a global function in the application's Jinja templates. It SHALL support
both setup styles: passing the application to the constructor, and calling `init_app(app)` later. One extension object
SHALL work with several applications.

#### Scenario: Setup through the constructor

- **WHEN** the extension is created with an application and a template renders `{{ spurl(base="http://example.com") }}`
- **THEN** the output is `http://example.com`

#### Scenario: Deferred setup with several applications

- **WHEN** an extension created without an application has `init_app` called for two applications
- **THEN** `spurl` works in the templates of both applications

### Requirement: Setup has no side effects

Creating the extension or importing the package SHALL NOT change any application. Only `init_app`, or a constructor that
receives an application, SHALL register the function, and only in that application.

#### Scenario: Unregistered application

- **WHEN** the extension is set up for one application and a template of another application calls `spurl`
- **THEN** rendering fails because `spurl` is undefined in that template

### Requirement: Template arguments follow the builder

In templates, `spurl` SHALL accept the same arguments and SHALL behave the same as the URL builder. It SHALL accept values
from any Jinja expression, including template variables and the result of `url_for()`.

#### Scenario: Value from url_for

- **WHEN** a template renders `{{ spurl(base="http://example.com/", path=url_for("index")) }}` and the `index` route is `/`
- **THEN** the output is `http://example.com/`

#### Scenario: Result stored in a variable

- **WHEN** a template contains `{% set link = spurl(base=current, set_query={"page": 2}) %}{{ link }}` and `current` is `http://example.com/?page=1`
- **THEN** the output is `http://example.com/?page=2`

#### Scenario: Context value with template syntax is not evaluated

- **WHEN** a template renders `{{ spurl(base="http://example.com/", path=user_input) }}` and `user_input` is `{{ config }}`
- **THEN** the application config is not read or rendered, and the output contains no data from it

### Requirement: Output is escaped by the environment

The output of `spurl` SHALL be escaped by the template environment's autoescape setting, the same as any other string. The
extension SHALL NOT mark the result as safe.

#### Scenario: Autoescaped template

- **WHEN** an HTML template with autoescape on renders `{{ spurl(base="http://example.com", query="a=b&c=d") }}`
- **THEN** the output is `http://example.com?a=b&amp;c=d`

#### Scenario: Autoescape off

- **WHEN** a template with autoescape off renders `{{ spurl(base="http://example.com", query="a=b&c=d") }}`
- **THEN** the output is `http://example.com?a=b&c=d`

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
