Changes
-------

0.3.0 (2026-12-24)
~~~~~~~~~~~~~~~~~~

* Fixed query argument handling to match django-spurl: repeated parameters and
  flag parameters are preserved, mapping keys such as ``self`` and non-string
  keys are accepted, empty query input leaves the existing query unchanged where
  appropriate, and ``None`` query arguments are treated as empty values.

* ``None`` is now treated the same as an empty string for every argument, matching
  django-spurl. Empty and ``None`` non-query values no longer raise ``TypeError`` or
  ``AttributeError``, and copying from a URL without a scheme or host leaves those
  components unchanged. As a result, ``base=None`` produces ``""`` instead of
  ``"None"``, and the ``ValueError`` message for ``secure=None`` names ``''``.

* Missing Jinja template variables are now treated as empty strings for every
  ``spurl`` argument, including list items and mapping values, as documented.
  ``StrictUndefined`` still raises and ``DebugUndefined`` keeps its marker.
  Query arguments also preserve repeated values from multidicts such as
  ``request.args``. The ``secure`` ``ValueError`` message now begins with
  ``Invalid spurl secure value:``.

0.2.0 (2026-11-30)
~~~~~~~~~~~~~~~~~~

* **Breaking:** ``secure`` accepts only booleans and the strings
  ``"true"``, ``"on"``, ``"false"`` and ``"off"`` (in any case). Any other
  value, such as ``"yes"``, ``"1"``, ``None`` or a missing template
  variable, raises ``ValueError`` instead of silently giving ``http``.

0.1.0 (2026-11-29)
~~~~~~~~~~~~~~~~~~

First release of flask-spurl, a port of django-spurl 0.6.9 to Flask.

* The ``{% spurl %}`` tag is replaced by the Jinja function ``spurl(...)``,
  registered by the ``flask_spurl.Spurl`` extension. The same builder is
  available in Python as ``flask_spurl.build_url``.
* Argument names and their meaning are kept. A repeated argument is
  passed as a list, and ``as var`` is replaced by ``{% set %}``.
* Argument values are no longer rendered as templates. In django-spurl,
  data passed to the tag could run template code (template injection).
* The ``autoescape`` argument is removed; escaping follows the Jinja
  environment.
* Unknown arguments and calls without arguments raise ``TypeError``.
* Requires Python 3.12+, Flask 3.1+ and urlobject 3.0+.
