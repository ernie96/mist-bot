"""Control by AI agents that aren't on this computer: the MCP server over http (Streamable HTTP).

The open window runs it while Settings, Control allows it (gui/remote.py). It listens on 127.0.0.1
only: what makes it reachable is a program the player runs in front of it, such as Tailscale Funnel or
Serve, which also does the https. Everything under /mcp needs a token (webauth.py). The other paths are
the sign-in that gives one: the two /.well-known documents, /register, /authorize, /token and /revoke.

The address the player typed in Settings is the only one used in the documents and links, never what a
request claims in its Host header. Its texts are English only, as the tools' are.
"""

from __future__ import annotations

import html
import http.client
import ipaddress
import json
import os
import socket
import socketserver
import ssl
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import certifi

from . import __version__, applog, jsonio, mcpserver, webauth
from .errors import carry_on
from .webauth import AuthError, Client

MCP_PATH = "/mcp"
SCOPE = "uncle-farmer"
DEFAULT_PORT = 8765
LONGEST_BODY = 1024 * 1024          # bytes, for a call with a good token
LONGEST_FORM = 16 * 1024            # ... and for everybody else
MOST_AT_ONCE = 32                   # requests; one more is turned away
SOCKET_WAIT = 30.0                  # seconds a request may say nothing
READ_WAIT = 20.0                    # ... and to arrive whole, so slow callers can't hold every place
WRONG_KEY_WAIT = 1.0                # seconds a wrong access key takes to be refused
RESOURCE_DOC = "/.well-known/oauth-protected-resource"
SERVER_DOC = "/.well-known/oauth-authorization-server"


def clean_address(text: str) -> str:
    """The address as typed -> "https://host[:port]". ValueError (English) when it can't be one."""
    raw = text.strip()
    if "://" not in raw:
        raw = "https://" + raw
    u = urllib.parse.urlsplit(raw)
    host, port = (u.hostname or "").rstrip("."), u.port
    if not host or not host.isascii() or any(c in host for c in " \"'<>\\") or "@" in u.netloc or u.query or u.fragment:
        raise ValueError("not a web address")
    if u.path.rstrip("/") not in ("", MCP_PATH):
        raise ValueError("the address can't have a path")
    if u.scheme != "https" and not (u.scheme == "http" and host in ("127.0.0.1", "localhost")):
        raise ValueError("the address has to start with https")
    return "%s://%s%s" % (u.scheme, "[%s]" % host if ":" in host else host, ":%d" % port if port else "")


def tailscale_exe() -> str:
    return os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Tailscale", "tailscale.exe")


def tailscale_address(exe: str | None = None) -> str | None:
    """This computer's own https address in Tailscale, or None (not installed, not signed in). Only asks."""
    exe = exe or tailscale_exe()
    if not os.path.isfile(exe):
        return None
    try:
        done = subprocess.run([exe, "status", "--json"], capture_output=True, timeout=10, stdin=subprocess.DEVNULL,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False)
        data: Any = json.loads(done.stdout.decode("utf-8", "replace"))
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    me: Any = data.get("Self") if jsonio.is_object(data) else None
    name: Any = me.get("DNSName") if jsonio.is_object(me) else None
    return "https://" + name.rstrip(".") if isinstance(name, str) and name.strip(".") else None


# ------------------------------------------------------------ a client that is named by a web address
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: Any, msg: Any, headers: Any, newurl: Any) -> None:
        return None


def fetch_client(url: str) -> Client:
    """The client document (CIMD) at an https client_id. Asked for only after the player gave the access
    key, so a stranger can't make this computer fetch anything; never from an address inside a home network."""
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.path in ("", "/") or not webauth.redirect_ok(url):
        raise AuthError("invalid_client", "This client's address can't be used.")
    try:
        found = {str(a[4][0]) for a in socket.getaddrinfo(u.hostname, u.port or 443, type=socket.SOCK_STREAM)}
        if not found or not all(ipaddress.ip_address(a.split("%")[0]).is_global for a in found):
            raise AuthError("invalid_client", "This client's address isn't on the internet.")
        context = ssl.create_default_context(cafile=certifi.where())
        context.load_default_certs(ssl.Purpose.SERVER_AUTH)
        opener = urllib.request.build_opener(_NoRedirect(), urllib.request.HTTPSHandler(context=context))
        request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "UncleFarmer"})
        with opener.open(request, timeout=10) as answer:
            doc: Any = json.loads(answer.read(64 * 1024).decode("utf-8"))
    except (OSError, ValueError, http.client.HTTPException) as e:
        raise AuthError("invalid_client", "This client's document couldn't be read: %s" % e) from e
    if not jsonio.is_object(doc) or doc.get("client_id") != url:
        raise AuthError("invalid_client", "This client's document isn't its own.")
    return webauth.client_from(doc, url)


# ------------------------------------------------------------ the server
class _Caller(mcpserver.Bridge):
    """Passes a tool straight to the window's end, in place of the named pipe."""

    def __init__(self, call: Callable[[str, dict[str, Any]], dict[str, Any]]) -> None:
        super().__init__()
        self._call = call

    def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        return self._call(tool, args)


class WebServer(ThreadingHTTPServer):
    """call(tool, args, who): does a tool, as RemoteControl.handle. signed_in(name): an agent got its tokens."""
    daemon_threads = True
    block_on_close = False
    allow_reuse_address = False         # on Windows that would let another program share the port

    def __init__(self, base: str, port: int, access: webauth.Access,
                 call: Callable[[str, dict[str, Any], str], dict[str, Any]],
                 signed_in: Callable[[str], None] = lambda name: None,
                 fetch: Callable[[str], Client] = fetch_client) -> None:
        self.base, self.access, self.do_tool, self.signed_in, self.fetch = base, access, call, signed_in, fetch
        self.resource = base + MCP_PATH
        self.room = threading.BoundedSemaphore(MOST_AT_ONCE)
        super().__init__(("127.0.0.1", port), Handler)

    def server_bind(self) -> None:
        exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
        if exclusive is not None:
            self.socket.setsockopt(socket.SOL_SOCKET, exclusive, 1)
        socketserver.TCPServer.server_bind(self)        # (HTTPServer's own looks the computer's name up: slow)
        self.server_name, self.server_port = "127.0.0.1", self.server_address[1]

    def start(self) -> None:
        threading.Thread(target=self.serve_forever, daemon=True, name="unclefarmer-web").start()

    def stop(self) -> None:
        self.shutdown()
        self.server_close()

    def process_request(self, request: Any, client_address: Any) -> None:
        if not self.room.acquire(blocking=False):
            self.shutdown_request(request)
            return
        super().process_request(request, client_address)

    def process_request_thread(self, request: Any, client_address: Any) -> None:
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.room.release()

    def handle_error(self, request: Any, client_address: Any) -> None:
        e = sys.exc_info()[1]
        if isinstance(e, Exception) and not isinstance(e, OSError):         # (a caller that went away is nothing)
            carry_on(e, "answering an AI agent over the network")


class _Refused(Exception):
    """The request can't be read: the status to answer with."""

    def __init__(self, status: int, text: str) -> None:
        super().__init__(text)
        self.status = status


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "UncleFarmer"
    sys_version = ""
    timeout = SOCKET_WAIT
    server: WebServer  # pyright: ignore[reportIncompatibleVariableOverride]

    # -------------------------------------------------------------------------------- plumbing
    def setup(self) -> None:
        super().setup()
        self.late = threading.Timer(READ_WAIT, self._cut)
        self.late.daemon = True
        self.late.start()

    def finish(self) -> None:
        self.late.cancel()
        super().finish()

    def _cut(self) -> None:
        """The request took too long to arrive: the connection ends."""
        try:
            self.connection.shutdown(socket.SHUT_RDWR)
        except OSError:                 # it ended by itself
            pass

    def log_message(self, format: str, *args: Any) -> None:
        """Nothing from here goes to the console or a log: a line could hold a code or a token."""

    def answer(self, status: int, body: bytes = b"", kind: str = "application/json",
               headers: dict[str, str] | None = None) -> None:
        """One answer, and the connection ends with it (the program in front opens another for the next)."""
        self.close_connection = True
        self.send_response(status)
        for name, value in {"Content-Length": str(len(body)), "Connection": "close", "Cache-Control": "no-store",
                            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                            **(headers or {})}.items():
            self.send_header(name, value)
        if body:
            self.send_header("Content-Type", kind)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def answer_json(self, status: int, obj: object, headers: dict[str, str] | None = None) -> None:
        self.answer(status, json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8"), headers=headers)

    def oauth_error(self, status: int, code: str, text: str) -> None:
        self.answer_json(status, {"error": code, "error_description": text})

    def body(self, most: int) -> bytes:
        data = self._body(most)
        self.late.cancel()              # all here: the tool it calls may take its time
        return data

    def _body(self, most: int) -> bytes:
        """The request's body, whole or in chunks (a proxy sends chunks when it wasn't told the length)."""
        coding, length = self.headers.get("Transfer-Encoding"), self.headers.get_all("Content-Length") or []
        if coding is not None:
            if length or coding.strip().lower() != "chunked":
                raise _Refused(400, "Transfer-Encoding can't be read")
            return self._chunks(most)
        if len(length) != 1 or not (length[0].isascii() and length[0].isdigit()):
            raise _Refused(411 if not length else 400, "Content-Length is needed")
        if int(length[0]) > most:
            raise _Refused(413, "too long")
        data = self.rfile.read(int(length[0]))
        if len(data) != int(length[0]):
            raise _Refused(400, "the request ended early")
        return data

    def _chunks(self, most: int) -> bytes:
        out = b""
        while True:
            size = self.rfile.readline(1024).split(b";")[0].strip()
            if not size or len(size) > 8 or any(c not in b"0123456789abcdefABCDEF" for c in size):
                raise _Refused(400, "a chunk can't be read")
            n = int(size, 16)
            if n == 0:
                return out                      # (what may follow is trailers; the connection ends here)
            if len(out) + n > most:
                raise _Refused(413, "too long")
            piece = self.rfile.read(n)
            if len(piece) != n or self.rfile.readline(3) != b"\r\n":
                raise _Refused(400, "a chunk ended early")
            out += piece

    def refuse(self, status: int, headers: dict[str, str] | None = None) -> None:
        """An answer without a look at the body. What was sent is read and dropped first: closing on unread
        bytes would break the connection before the answer got through."""
        try:
            if self.headers.get("Content-Length") or self.headers.get("Transfer-Encoding"):
                self.body(LONGEST_FORM)
        except _Refused:
            pass
        self.answer(status, headers=headers)

    def form(self) -> dict[str, str]:
        """A form's fields; one given twice is refused, as OAuth asks."""
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            raise _Refused(415, "send application/x-www-form-urlencoded")
        return self.fields(self.body(LONGEST_FORM).decode("utf-8", "replace"))

    @staticmethod
    def fields(text: str) -> dict[str, str]:
        try:
            pairs = urllib.parse.parse_qsl(text, keep_blank_values=True, max_num_fields=40)
        except ValueError as e:
            raise _Refused(400, "too many fields") from e
        if len({k for k, _v in pairs}) != len(pairs):
            raise _Refused(400, "a field is given twice")
        return dict(pairs)

    # -------------------------------------------------------------------------------- the paths
    def _route(self) -> None:
        path, _mark, query = self.path.partition("?")
        path = path.rstrip("/") or "/"
        pages: dict[tuple[str, str], Callable[[], None]] = {
            ("GET", RESOURCE_DOC): self.resource_doc, ("GET", RESOURCE_DOC + MCP_PATH): self.resource_doc,
            ("GET", SERVER_DOC): self.server_doc, ("GET", SERVER_DOC + MCP_PATH): self.server_doc,
            ("GET", "/authorize"): lambda: self.authorize_page(self.fields(query)),
            ("POST", "/authorize"): self.authorize, ("POST", "/register"): self.register,
            ("POST", "/token"): self.token, ("POST", "/revoke"): self.revoke, ("POST", MCP_PATH): self.mcp}
        try:
            page = pages.get((self.command, path))
            if page is not None:
                page()
            elif any(known == path for _method, known in pages):
                self.refuse(405, {"Allow": ", ".join(m for m, known in pages if known == path)})
            else:
                self.refuse(404)
        except _Refused as e:
            self.answer_json(e.status, {"error": "invalid_request", "error_description": str(e)})

    do_GET = do_POST = do_DELETE = do_HEAD = do_PUT = do_OPTIONS = _route

    def resource_doc(self) -> None:
        self.answer_json(200, {"resource": self.server.resource, "authorization_servers": [self.server.base],
                               "scopes_supported": [SCOPE], "bearer_methods_supported": ["header"],
                               "resource_name": "Uncle Farmer (Mist Bot)"})

    def server_doc(self) -> None:
        base = self.server.base
        self.answer_json(200, {
            "issuer": base, "authorization_endpoint": base + "/authorize", "token_endpoint": base + "/token",
            "registration_endpoint": base + "/register", "revocation_endpoint": base + "/revoke",
            "scopes_supported": [SCOPE], "response_types_supported": ["code"], "response_modes_supported": ["query"],
            "grant_types_supported": ["authorization_code", "refresh_token"],
            "token_endpoint_auth_methods_supported": ["none"], "revocation_endpoint_auth_methods_supported": ["none"],
            "code_challenge_methods_supported": ["S256"], "client_id_metadata_document_supported": True,
            "authorization_response_iss_parameter_supported": True})

    def register(self) -> None:
        try:
            doc: Any = json.loads(self.body(LONGEST_FORM).decode("utf-8"))
            if not jsonio.is_object(doc):
                raise ValueError
        except (ValueError, RecursionError):
            self.oauth_error(400, "invalid_client_metadata", "Send a JSON object.")
            return
        try:
            c = self.server.access.register(doc)
        except AuthError as e:
            self.oauth_error(400, e.code, str(e))
            return
        self.answer_json(201, {"client_id": c.client_id, "client_id_issued_at": int(time.time()), "client_name": c.name,
                               "redirect_uris": list(c.redirects), "grant_types": ["authorization_code", "refresh_token"],
                               "response_types": ["code"], "token_endpoint_auth_method": "none", "scope": SCOPE})

    # -------------------------------------------------------------------------------- signing in
    PASSED = ("client_id", "redirect_uri", "response_type", "code_challenge", "code_challenge_method", "state",
              "resource", "scope")

    def _client(self, q: dict[str, str], fetch: bool) -> Client | None:
        """Who asks. A client named by a web address is None until the player gave the key (fetch)."""
        client_id, redirect = q.get("client_id", ""), q.get("redirect_uri", "")
        if client_id.startswith("https://"):
            if not webauth.redirect_ok(client_id) or not webauth.redirect_ok(redirect):
                raise AuthError("invalid_request", "The client's address or redirect_uri can't be used.")
            client = self.server.fetch(client_id) if fetch else None
        else:
            client = self.server.access.client(client_id)
            if client is None:
                raise AuthError("invalid_client", "This client isn't registered here. Remove the connection in the "
                                                  "agent's app and add it again.")
        if client is not None and redirect not in client.redirects:
            raise AuthError("invalid_request", "redirect_uri isn't one this client registered.")
        return client

    def _wrong(self, q: dict[str, str]) -> tuple[str, str] | None:
        """What the client asked wrongly, to be told to the client: (error, sentence)."""
        if q.get("response_type") != "code":
            return "unsupported_response_type", "response_type is code."
        if q.get("code_challenge_method") != "S256" or len(q.get("code_challenge", "")) != 43:
            return "invalid_request", "PKCE with S256 is needed."
        if not self._resource_ok(q.get("resource")):
            return "invalid_target", "resource is %s." % self.server.resource
        return None

    def _resource_ok(self, asked: str | None) -> bool:
        return asked is None or asked.rstrip("/") in (self.server.resource, self.server.base)

    def _back(self, q: dict[str, str], **params: str) -> None:
        """The browser back to the agent, with a code or an error."""
        params["iss"] = self.server.base
        if "state" in q:
            params["state"] = q["state"]
        uri = q["redirect_uri"]
        self.answer(303, headers={"Location": uri + ("&" if "?" in uri else "?") + urllib.parse.urlencode(params)})

    def page(self, status: int, title: str, inside: str) -> None:
        text = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
                'content="width=device-width, initial-scale=1"><title>%s</title><style>body{font:1.1em sans-serif;'
                'max-width:36em;margin:2em auto;padding:0 1em}input,button{font:inherit;padding:.4em}input{width:100%%;'
                'box-sizing:border-box}</style></head><body><main><h1>%s</h1>%s</main></body></html>'
                % (html.escape(title), html.escape(title), inside))
        self.answer(status, text.encode("utf-8"), "text/html; charset=utf-8", {
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
            "X-Frame-Options": "DENY"})

    def authorize_page(self, q: dict[str, str], problem: str = "") -> None:
        try:
            client = self._client(q, fetch=False)
        except AuthError as e:
            self.page(400, "Uncle Farmer: this can't be connected", "<p>%s</p>" % html.escape(str(e)))
            return
        wrong = self._wrong(q)
        if wrong is not None:
            # (anybody can register an address: without the key nobody is sent to one)
            self.page(400, "Uncle Farmer: this can't be connected", "<p>%s</p>" % html.escape(wrong[1]))
            return
        host = urllib.parse.urlsplit(q["redirect_uri"]).netloc
        name = client.name if client is not None else urllib.parse.urlsplit(q["client_id"]).netloc
        hidden = "".join('<input type="hidden" name="%s" value="%s">' % (k, html.escape(q[k])) for k in self.PASSED if k in q)
        self.page(200, "Let an AI agent control Uncle Farmer?", (
            '%s<p>It calls itself %s, and you go back to %s afterwards.</p><p>It will be able to do what you can do in '
            'Uncle Farmer: run and stop the bot, change settings, spend arnebia and write in the chat. Go on only if '
            'you started this yourself.</p><form method="post" action="/authorize">%s<p><label for="key">Access key '
            '(Uncle Farmer: File, Settings, Control, Copy the access key)</label><br><input id="key" name="key" '
            'type="password" autocomplete="off" required%s></p><p><button name="choice" value="allow">Allow</button> '
            '<button name="choice" value="deny" formnovalidate>Don\'t allow</button></p></form>') % (
                '<p id="problem" role="alert">%s</p>' % html.escape(problem) if problem else "", html.escape(name),
                html.escape(host), hidden, ' aria-describedby="problem" aria-invalid="true" autofocus' if problem else ""))

    def authorize(self) -> None:
        q = self.form()
        if q.get("choice") == "deny":
            self.page(200, "Not allowed", "<p>Nothing was connected. You can close this page.</p>")
            return
        if not self.server.access.key_ok(q.get("key", "")):
            time.sleep(WRONG_KEY_WAIT)
            self.authorize_page(q, "That isn't the access key. Copy it again in Uncle Farmer.")
            return
        try:
            client = self._client(q, fetch=True)
        except AuthError as e:
            self.page(400, "Uncle Farmer: this can't be connected", "<p>%s</p>" % html.escape(str(e)))
            return
        wrong = self._wrong(q)
        if client is None or wrong is not None:
            wrong = wrong or ("server_error", "The client can't be read.")
            self._back(q, error=wrong[0], error_description=wrong[1])
            return
        code = self.server.access.new_code(client, q["redirect_uri"], q["code_challenge"], self.server.resource)
        self._back(q, code=code)

    def token(self) -> None:
        q = self.form()
        access, how = self.server.access, q.get("grant_type")
        try:
            if not self._resource_ok(q.get("resource")):
                raise AuthError("invalid_target", "resource is %s." % self.server.resource)
            if how == "authorization_code":
                tokens = access.redeem(q.get("code", ""), q.get("client_id", ""), q.get("redirect_uri", ""),
                                       q.get("code_verifier", ""))
                name = access.who(tokens["access_token"], self.server.resource)
                self.server.signed_in(name or "An AI agent")
            elif how == "refresh_token":
                tokens = access.refresh(q.get("refresh_token", ""), q.get("client_id", ""))
            else:
                raise AuthError("unsupported_grant_type", "grant_type is authorization_code or refresh_token.")
        except AuthError as e:
            self.oauth_error(400, e.code, str(e))
            return
        self.answer_json(200, {**tokens, "scope": SCOPE})

    def revoke(self) -> None:
        self.server.access.revoke(self.form().get("token", ""))
        self.answer(200)

    # -------------------------------------------------------------------------------- the tools
    def mcp(self) -> None:
        origin = self.headers.get("Origin")
        if origin is not None and not origin.startswith("https://") and origin != self.server.base:
            self.refuse(403)            # a web page made to point at this computer (its origin is plain http)
            return
        scheme, _space, token = (self.headers.get("Authorization") or "").partition(" ")
        who = self.server.access.who(token.strip(), self.server.resource) if scheme.lower() == "bearer" and token else None
        if who is None:
            challenge = 'Bearer resource_metadata="%s%s%s", scope="%s"' % (self.server.base, RESOURCE_DOC, MCP_PATH, SCOPE)
            if token:
                challenge += ', error="invalid_token", error_description="Sign in again."'
            self.refuse(401, {"WWW-Authenticate": challenge})
            return
        caller = _Caller(lambda tool, args: self.server.do_tool(tool, args, who))
        try:
            msg: Any = json.loads(self.body(LONGEST_BODY).decode("utf-8"))
        except (ValueError, RecursionError):
            self.answer_json(400, mcpserver.problem(None, -32700, "Parse error"))
            return
        if jsonio.is_array(msg):            # a batch (2025-03-26)
            replies = [r for r in (mcpserver.handle(m, caller) for m in msg[:50]) if r is not None]
            if replies:
                self.answer_json(200, replies)
            else:
                self.answer(202)
            return
        wrong = mcpserver.header_problem(msg, dict(self.headers.items()))
        reply = wrong or mcpserver.handle(msg, caller)
        if reply is None:
            self.answer(202)
            return
        self.answer_json(mcpserver.http_status(msg, reply), reply)


def start(base: str, port: int, call: Callable[[str, dict[str, Any], str], dict[str, Any]],
          signed_in: Callable[[str], None]) -> WebServer:
    """Listening from now on. OSError when the port is taken or the key can't be written."""
    server = WebServer(base, port, webauth.shared(), call, signed_in)
    server.start()
    applog.write("control over the network: listening on 127.0.0.1:%d for %s (%s)" % (port, base, __version__))
    return server
