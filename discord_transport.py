"""Direct, authenticated connections to Discord and private token loading."""
import os
import re
import stat
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

API = "https://discord.com/api/v10"
GATEWAY_QUERY = "/?v=10&encoding=json"
GATEWAY = "wss://gateway.discord.gg" + GATEWAY_QUERY
_GATEWAY_HOST = re.compile(r"(?:gateway|[a-z0-9-]+-[a-z0-9-]+)\.discord\.gg")


class _NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_discord(request, timeout):
    """Only Discord's HTTPS API, without redirects or inherited proxies."""
    url = urlsplit(request.full_url)
    if url.scheme != "https" or url.netloc != "discord.com" \
            or not url.path.startswith("/api/v10/"):
        raise ValueError("Discord API URL is outside the allowed endpoint")
    return _DIRECT_OPENER.open(request, timeout=timeout)


_DIRECT_OPENER = build_opener(ProxyHandler({}), _NoRedirects())


def gateway_url(resume_url=None):
    """Keep reconnect credentials on Discord's Gateway hosts."""
    if isinstance(resume_url, str):
        try:
            url = urlsplit(resume_url)
        except ValueError:
            return GATEWAY
        if url.scheme == "wss" and _GATEWAY_HOST.fullmatch(url.netloc) \
                and url.path in ("", "/") and not url.query and not url.fragment:
            return "wss://" + url.netloc + GATEWAY_QUERY
    return GATEWAY


def connect_gateway(websockets, url, **options):
    connect = websockets.connect
    if not hasattr(websockets, "__version__"):
        return connect(url, **options)  # offline test double
    if not hasattr(connect, "process_redirect"):
        raise RuntimeError("Install the supported websockets version from requirements.txt")

    class DirectGateway(connect):
        def process_redirect(self, exc):
            return exc

    return DirectGateway(url, proxy=None, **options)


def read_private_file(path, *, private_directory=False):
    """Read a small secret from a regular file owned by this OS account."""
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as handle:
        info = os.fstat(handle.fileno())
        private = not info.st_mode & 0o077
        if private_directory and not private:
            parent = os.stat(os.path.dirname(os.path.abspath(path)))
            private = parent.st_uid == os.getuid() and not parent.st_mode & 0o077
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() \
                or not private or info.st_nlink != 1:
            raise PermissionError("The secret file must be private and owned by this account")
        raw = handle.read(4097)
        if len(raw) > 4096:
            raise ValueError("The secret file is too large")
        return raw.decode("utf-8")


def read_token(sources, base_dir):
    for kind, source in sources:
        if kind == "env":
            token = os.environ.get(source, "").strip()
        else:
            try:
                path = os.path.join(base_dir, os.path.expanduser(source))
                token = read_private_file(path).strip()
            except (OSError, ValueError):
                continue
        if token and not any(c.isspace() for c in token):
            return token
    return None
