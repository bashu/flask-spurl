Example
=======

A minimal Flask app for trying out ``flask-spurl`` by hand.

Run it from the repository root with `uv <https://docs.astral.sh/uv/>`_:

.. code-block:: bash

    uv run flask --app example.app run

Then open http://127.0.0.1:5000/. Each click on the link switches the
``sort`` query parameter between ``ascending`` and ``descending``, and the
rest of the URL stays as it is.
