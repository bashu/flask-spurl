from flask import Flask
from flask import render_template

from flask_spurl import Spurl

app = Flask(__name__)
Spurl(app)


@app.get("/")
def index() -> str:
    """Render a page with a link that toggles the ``sort`` query parameter."""
    return render_template("index.html")
