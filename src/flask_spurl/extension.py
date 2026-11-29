"""Flask extension that adds ``spurl`` to Jinja templates."""

from flask import Flask

from .builder import build_url


class Spurl:
    """Makes ``spurl(...)`` available in the Jinja templates of a Flask app.

    Pass the app to the constructor, or call :meth:`init_app` later.
    One instance can be set up for several apps.
    """

    def __init__(self, app: Flask | None = None) -> None:
        if app is not None:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """Register ``spurl`` as a template global of ``app``."""
        app.add_template_global(build_url, name="spurl")
        app.extensions["spurl"] = self
