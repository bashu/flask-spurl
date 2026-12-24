"""Build URLs from ordered keyword arguments, independently of any web framework."""

import re
from collections.abc import Mapping
from typing import Any

from urlobject import URLObject
from urlobject.query_string import QueryString

TRUE_RE = re.compile(r"^(true|on)$", flags=re.IGNORECASE)
FALSE_RE = re.compile(r"^(false|off)$", flags=re.IGNORECASE)


def convert_to_boolean(value: object) -> bool:
    """Return a boolean as is, and read ``true``/``on`` or ``false``/``off`` strings.

    String matching ignores case. Any other value raises ``ValueError``.
    """
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        if TRUE_RE.match(value):
            return True

        if FALSE_RE.match(value):
            return False

    msg = (
        f"Invalid spurl secure value: {value!r}. "
        "Use True, False, 'true', 'on', 'false' or 'off'."
    )
    raise ValueError(msg)


def parse_query(value: str | Mapping[str, Any] | None) -> QueryString:
    """Return a query string, mapping or ``None`` as a ``QueryString``.

    Strings are parsed so repeated parameters and flag parameters are preserved.
    Mappings are passed through ``QueryString.set_params`` positionally so
    repeated values, non-string keys and keys named ``self`` are preserved.
    Multidicts, such as Werkzeug's ``MultiDict``, keep their repeated values
    through ``lists()``. ``None`` is treated as an empty query.
    """
    if value is None:
        return QueryString("")

    if isinstance(value, str):
        return QueryString(value)

    lists = getattr(value, "lists", None)

    if callable(lists):
        value = dict(lists())

    return QueryString().set_params(value)


def _query_items(
    value: str | Mapping[str, Any] | None,
) -> list[tuple[str, str | None]]:
    """Return query parameters as a list of ``(name, value)`` pairs."""
    return list(parse_query(value).list)


class URLBuilder:
    """Builds a URL by applying spurl arguments one by one, in the order given.

    Each supported argument ``name`` has a ``handle_<name>`` method.
    """

    def __init__(self) -> None:
        self.url = URLObject()

    def build(self, arguments: Mapping[str, Any]) -> str:
        """Apply ``arguments`` in order and return the resulting URL.

        A list or tuple value applies its argument once per item.
        Raises ``TypeError`` when there are no arguments or some are not supported.
        """
        if not arguments:
            msg = "spurl takes at least one argument"
            raise TypeError(msg)

        if unknown := [name for name in arguments if name not in SUPPORTED_ARGUMENTS]:
            msg = f"Unsupported spurl arguments: {', '.join(unknown)}"
            raise TypeError(msg)

        for name, value in arguments.items():
            handler = getattr(self, f"handle_{name}")
            items = value if isinstance(value, list | tuple) else (value,)

            for item in items:
                handler("" if item is None else item)

        self.set_sensible_defaults()

        return str(self.url)

    def handle_base(self, value: str) -> None:
        self.url = URLObject(value)

    def handle_auth(self, value: str) -> None:
        self.url = self.url.with_auth(*value.split(":", 1))

    def handle_secure(self, value: bool | str) -> None:  # noqa: FBT001
        scheme = "https" if convert_to_boolean(value) else "http"
        self.url = self.url.with_scheme(scheme)

    def handle_query(self, value: str | Mapping[str, Any] | None) -> None:
        self.url = self.url.with_query(parse_query(value))

    def handle_query_from(self, value: str | None) -> None:
        self.url = self.url.with_query(URLObject(value).query)

    def handle_add_query(self, value: str | Mapping[str, Any] | None) -> None:
        query_items = _query_items(value)

        if not query_items:
            return

        self.url = self.url.with_query(self.url.query.add_params(query_items))

    def handle_add_query_from(self, value: str | None) -> None:
        self.handle_add_query(URLObject(value).query)

    def handle_set_query(self, value: str | Mapping[str, Any] | None) -> None:
        query_items = _query_items(value)

        if not query_items:
            return

        names = [name for name, _ in query_items]
        query = self.url.query.del_params(names).add_params(query_items)
        self.url = self.url.with_query(query)

    def handle_set_query_from(self, value: str | None) -> None:
        self.handle_set_query(URLObject(value).query)

    def handle_remove_query_param(self, value: str | None) -> None:
        if value is None:
            value = ""

        if "=" in value:
            name, param_value = value.split("=", 1)
            self.url = self.url.del_query_param_value(name, param_value)

        else:
            self.url = self.url.del_query_param(value)

    def handle_remove_query_params_except(self, value: str) -> None:
        params_to_keep = value.split(" ")
        params_to_remove = [
            name for name, _ in self.url.query_list if name not in params_to_keep
        ]
        self.url = self.url.with_query(self.url.query.del_params(params_to_remove))

    def handle_toggle_query(self, value: str | Mapping[str, Any] | None) -> None:
        current_query = self.url.query.dict

        if value is None:
            items: list[tuple[Any, Any]] = []
        elif isinstance(value, str):
            items = list(QueryString(value).dict.items())
        elif isinstance(value, Mapping):
            lists = getattr(value, "lists", None)

            if callable(lists):
                items = [(name, values[-1]) for name, values in lists() if values]
            else:
                items = list(value.items())
        else:
            items = list(parse_query(value).dict.items())

        for name, values in items:
            first, second = values.split(",") if isinstance(values, str) else values

            if name in current_query and current_query[name] == first:
                self.url = self.url.set_query_param(name, second)

            else:
                self.url = self.url.set_query_param(name, first)

    def handle_scheme(self, value: str) -> None:
        if value:
            self.url = self.url.with_scheme(value)

    def handle_scheme_from(self, value: str) -> None:
        url = URLObject(value)

        if url.scheme:
            self.url = self.url.with_scheme(url.scheme)

    def handle_host(self, value: str) -> None:
        if value:
            self.url = self.url.with_hostname(value)

    def handle_host_from(self, value: str) -> None:
        url = URLObject(value)

        if url.hostname:
            self.url = self.url.with_hostname(url.hostname)

    def handle_path(self, value: str) -> None:
        self.url = self.url.with_path(value)

    def handle_path_from(self, value: str) -> None:
        self.url = self.url.with_path(URLObject(value).path)

    def handle_add_path(self, value: str) -> None:
        self.url = self.url.add_path(value)

    def handle_add_path_from(self, value: str) -> None:
        self.url = self.url.add_path(URLObject(value).path.removeprefix("/"))

    def handle_fragment(self, value: str) -> None:
        self.url = self.url.with_fragment(value)

    def handle_fragment_from(self, value: str) -> None:
        self.url = self.url.with_fragment(URLObject(value).fragment)

    def handle_port(self, value: int | str) -> None:
        if value != "":
            self.url = self.url.with_port(int(value))

    def handle_port_from(self, value: str) -> None:
        self.url = self.url.with_port(URLObject(value).port)

    def set_sensible_defaults(self) -> None:
        """Use ``http`` when the URL has a host but no scheme."""
        if self.url.hostname and not self.url.scheme:
            self.url = self.url.with_scheme("http")


SUPPORTED_ARGUMENTS = frozenset(
    name.removeprefix("handle_")
    for name in vars(URLBuilder)
    if name.startswith("handle_")
)


def build_url(**arguments: Any) -> str:
    """Build a URL from spurl arguments, applied in the order they are passed.

    For example, ``build_url(base="http://example.com/?page=1", set_query="page=2")``
    returns ``"http://example.com/?page=2"``.
    """
    return URLBuilder().build(arguments)
