Super URLs for Flask
====================

.. code:: text

               .=.,
              ;c =\
            __|  _/
          .'-'-._/-'-._
         /..   ____    \
        /  {{spurl()}}  \
       (  / \--\_>/-/'._ )
        \-;_/\__;__/ _/ _/
         '._}|==o==\{_\/
          /  /-._.--\  \_
         // /   /|   \ \ \
        / | |   | \;  |  \ \
       / /  | :/   \: \   \_\
      /  |  /.'|   /: |    \ \
      |  |  |--| . |--|     \_\
      / _/   \ | : | /___--._) \
     |_(---'-| >-'-| |       '-'
            /_/     \_\

.. image:: https://img.shields.io/pypi/v/flask-spurl.svg
    :target: https://pypi.org/project/flask-spurl/

.. image:: https://img.shields.io/pypi/pyversions/flask-spurl.svg
    :target: https://pypi.org/project/flask-spurl/

.. image:: https://github.com/bashu/flask-spurl/actions/workflows/test.yml/badge.svg
    :target: https://github.com/bashu/flask-spurl/actions/workflows/test.yml

**Spurl** is a Flask extension for building and changing URLs in Jinja
templates. Flask's ``url_for()`` builds links to your own routes; Spurl
works on any URL, yours or external: it adds, replaces, toggles or
removes query parameters, switches between ``http`` and ``https``,
changes the host, the path or the fragment, and so on. Typical uses are
pagination and sorting links, filters that keep the rest of the query,
and links to external sites that need extra parameters.

It is a port of `django-spurl <https://github.com/j4mie/django-spurl>`__
by `Jamie Matthews <http://www.j4mie.org/>`__ and is built on top of
Zachary Voase's `urlobject <https://github.com/zacharyvoase/urlobject/>`__.

Installation
------------

Spurl needs Python 3.12+ and Flask 3.1+.

.. code:: shell

    pip install flask-spurl

Set the extension up for your application:

.. code:: python

    from flask import Flask
    from flask_spurl import Spurl

    app = Flask(__name__)
    Spurl(app)

With the application factory pattern, create ``spurl = Spurl()`` once
and call ``spurl.init_app(app)`` inside the factory.

Usage
-----

The extension adds one function to your templates, ``spurl``. You call
it with keyword arguments, which are applied in the order you pass them.
The arguments are described fully below.

.. code:: html+jinja

    <a href="{{ spurl(base=request.url, set_query={"page": page + 1}) }}">Next page</a>

Values are ordinary Jinja expressions: literals, template variables,
``url_for()`` calls and so on. To keep the result for later, use
``{% set %}``:

.. code:: html+jinja

    {% set next_url = spurl(base=request.url, set_query={"page": 2}) %}

The same function is available in Python code as
``flask_spurl.build_url``.

Adding query parameters to URLs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Say you have a list of external URLs and need to add a
``referrer=mysite.com`` parameter to each. Writing
``{{ url }}?referrer=mysite.com`` breaks any URL that already has a
query: you get ``http://www.example.com?foo=bar?referrer=mysite.com``.
Spurl knows where the query is and adds the parameter to it:

.. code:: html+jinja

    {% for url, title in links %}
        <a href="{{ spurl(base=url, add_query="referrer=mysite.com") }}">{{ title }}</a>
    {% endfor %}

Query arguments take either a query string or a mapping. A mapping
with repeated keys, such as ``request.args``, keeps every value of
each parameter: ``spurl(base=request.url, set_query=request.args)``
replaces the current parameters with those in the request.

Matching the page's scheme
~~~~~~~~~~~~~~~~~~~~~~~~~~

To load images from a third-party API over ``https`` when the page
itself is served over ``https``:

.. code:: html+jinja

    {% for image_url in image_urls %}
        <img src="{{ spurl(base=image_url, secure=request.is_secure) }}">
    {% endfor %}

Using with ``url_for()``
~~~~~~~~~~~~~~~~~~~~~~~~

Spurl does not know your routes, but you can pass the result of
``url_for()`` to it:

.. code:: html+jinja

    <a href="{{ spurl(path=url_for("index"), query="foo=bar&bar=baz") }}">Click here!</a>

Available arguments
-------------------

base
    Parse the given URL and use it as the starting point. Without
    ``base``, Spurl builds the URL from the parts you pass.

scheme
    Set the scheme: ``spurl(base="http://example.com", scheme="ftp")``
    gives ``ftp://example.com``. ``scheme`` and ``secure`` only make
    sense for URLs that have a host: ``spurl(base="/foo/bar", scheme="https")``
    gives ``https:///foo/bar``.

secure
    Use ``https`` for ``True`` or the strings ``"true"`` and ``"on"``,
    and ``http`` for ``False`` or the strings ``"false"`` and ``"off"``
    (strings in any case). Any other value raises ``ValueError``.

host
    Set the host: ``spurl(base="http://example.com/some/path/", host="google.com")``
    gives ``http://google.com/some/path/``. A URL with a host and no
    scheme gets ``http``.

auth
    Set the user name and the password:
    ``spurl(base="https://example.com", auth="user:pass")`` gives
    ``https://user:pass@example.com``.

port
    Set the port from a number or a string:
    ``spurl(base="http://example.com/some/path/", port=8080)`` gives
    ``http://example.com:8080/some/path/``.

path
    Replace the path:
    ``spurl(base="http://example.com/some/path/", path="/different/")``
    gives ``http://example.com/different/``.

add_path
    Append to the path:
    ``spurl(base=static_url, add_path=["javascript", "lib", "jquery.js"])``
    gives ``http://cdn.example.com/javascript/lib/jquery.js`` when
    ``static_url`` is ``http://cdn.example.com``.

fragment
    Set the fragment:
    ``spurl(base="http://example.com/#old", fragment="new")`` gives
    ``http://example.com/#new``.

query
    Replace the whole query with a query string or a dict:
    ``spurl(base="http://example.com/", query="foo=bar&bar=baz")`` gives
    ``http://example.com/?foo=bar&bar=baz``.

add_query
    Add parameters (a query string or a dict) to the existing query:
    ``spurl(base="http://example.com/?foo=bar", add_query="bar=baz")``
    gives ``http://example.com/?foo=bar&bar=baz``.

set_query
    Like ``add_query``, but replaces existing parameters with the same
    name: ``spurl(base="http://example.com/?foo=bar", set_query="foo=baz")``
    gives ``http://example.com/?foo=baz``.

toggle_query
    Switch a parameter between two values, which is handy for sort
    links. The values are given as ``"name=first,second"`` or as a dict
    of pairs, ``{"sort": ("ascending", "descending")}``. If the
    parameter is set to the first value, it gets the second one;
    otherwise it gets the first one:

    .. code:: html+jinja

        <a href="{{ spurl(base=request.full_path, toggle_query="sort=ascending,descending") }}">Reverse order</a>

remove_query_param
    Remove a parameter, or only one of its values:
    ``spurl(base="http://example.com/?foo=bar&bar=baz&bar=foo", remove_query_param="bar=foo")``
    gives ``http://example.com/?foo=bar&bar=baz``.

remove_query_params_except
    Remove all parameters except the ones listed, separated by spaces:
    ``spurl(base="http://example.com/?foo=bar&bar=baz&baz=foo", remove_query_params_except="baz")``
    gives ``http://example.com/?baz=foo``.

``_from`` arguments
~~~~~~~~~~~~~~~~~~~

These take a full URL, extract one part of it, and apply it as the
argument without ``_from`` would: ``query_from``, ``add_query_from``,
``set_query_from``, ``scheme_from``, ``host_from``, ``path_from``,
``add_path_from``, ``fragment_from`` and ``port_from``. For example,
``spurl(base="http://example.com/foo/bar/?foo=bar", path_from="http://another.com/something/?bar=foo")``
gives ``http://example.com/something/?foo=bar``.

Repeating an argument
~~~~~~~~~~~~~~~~~~~~~

To apply an argument several times, pass a list:
``spurl(base="http://example.com/?foo=bar&bar=baz", remove_query_param=["foo", "bar"])``
gives ``http://example.com/``. Each argument is applied once, with all
its items, in the order of the call. If you need, say, ``add_query``,
then ``set_query``, then ``add_query`` again, nest the calls:
``spurl(base=spurl(base=url, add_query="a=1", set_query="b=2"), add_query="c=3")``.

Unknown arguments, and calls without arguments, raise ``TypeError``.
Spurl treats a missing Jinja template variable as an empty string, so
``spurl(base=missing)`` quietly gives an empty URL, and the same
applies to every argument, including items of a list and values in a
mapping. Set ``app.jinja_env.undefined = jinja2.StrictUndefined`` to
make missing variables fail instead.

Escaping and security
---------------------

Spurl returns a plain string, so Jinja escapes it like any other value:
an ``&`` in an HTML template is rendered as ``&amp;``, which is correct
inside ``href`` attributes. Do not add ``|safe`` to Spurl output that
contains user data.

Argument values are used as they are and are never rendered as
templates, so they are safe to take from user input. Spurl does not
check the resulting URL, though: if ``base`` or ``scheme`` comes from
user input, the link can point anywhere, including ``javascript:`` URLs.
Pass only trusted values there.

Coming from django-spurl
------------------------

The arguments and their meaning are the same. The differences:

- ``{% spurl a=1 b=2 %}`` becomes ``{{ spurl(a=1, b=2) }}``, and
  ``{% spurl ... as var %}`` becomes ``{% set var = spurl(...) %}``.
- A keyword repeated in the tag becomes a list:
  ``add_query="a=1" add_query="b=2"`` becomes ``add_query=["a=1", "b=2"]``.
- Nested tags such as ``path="{\% url 'home' %\}"`` and inner variables
  such as ``query="foo={{ bar }}"`` are gone: use Jinja expressions
  instead, ``path=url_for("home")`` and ``query="foo=" ~ bar`` (or
  ``set_query={"foo": bar}``). django-spurl rendered every string
  argument as a template, so data passed to it could run template code;
  flask-spurl never does this.
- The ``autoescape`` argument is gone; escaping follows the Jinja
  environment.
- Unknown arguments raise ``TypeError`` instead of being ignored.
- ``secure`` accepts only booleans and ``"true"``, ``"on"``,
  ``"false"`` or ``"off"``; other values raise ``ValueError`` instead
  of meaning ``http``.

Development
-----------

To contribute, fork the `repository <https://github.com/bashu/flask-spurl/>`__,
make your changes, add tests, and open a pull request. Run the tests with
`uv <https://docs.astral.sh/uv/>`__:

.. code:: shell

    uv run pytest

To run them for every supported Python version, use
`tox <https://tox.wiki>`__:

.. code:: shell

    uvx --with tox-uv --with tox-gh tox

(Un)license
-----------

This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or
distribute this software, either in source code form or as a compiled
binary, for any purpose, commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of
this software dedicate any and all copyright interest in the software to
the public domain. We make this dedication for the benefit of the public
at large and to the detriment of our heirs and successors. We intend
this dedication to be an overt act of relinquishment in perpetuity of
all present and future rights to this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.

For more information, please refer to http://unlicense.org/

Artwork credit
--------------

Superman ASCII art comes from http://ascii.co.uk/art/superman
