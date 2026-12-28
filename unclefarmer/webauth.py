"""Who may control the bot over the network (webserver.py): the access key and the OAuth sign-ins.

An AI agent that runs somewhere else (ChatGPT, Meta's Muse) reaches the open window through an https
address the player set up, with Tailscale Funnel for one. It gets in with one of two things:

  - the access key itself, as a bearer token, for a program that can hold one;
  - a sign-in (OAuth 2.1 with PKCE), for one that can't: the browser opens a page of this server, the
    player pastes the access key there, and the agent gets tokens of its own. An access token lasts an
    hour; the refresh token is replaced each time it is used, and lapses after 90 days without use.

Kept in profiles/_web_access.json (a report leaves the _*.json files out): the key and the signing
secret encrypted for this Windows user, the tokens only as hashes. Registering a client stores nothing:
its id is its own registration, signed, so a stranger who finds the address can't fill the file.
"""

from __future__ import annotations

import base64
import ctypes
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
import urllib.parse
from collections.abc import Callable
from ctypes import wintypes
from dataclasses import dataclass
from typing import Any, cast

from . import jsonio, paths

FILE_NAME = "_web_access.json"          # in profiles/: an update never touches it
ACCESS_SECONDS = 3600
REFRESH_SECONDS = 90 * 24 * 3600
CODE_SECONDS = 300
REFRESH_GRACE = 120                     # a refresh whose answer got lost may be asked again this long
MOST_GRANTS = 50
MOST_REDIRECTS = 5
LONGEST_URI = 500
KEY_CLIENT = "a program with the access key"


class AuthError(Exception):
    """An OAuth error: its code and a sentence for whoever reads the answer."""

    def __init__(self, code: str, text: str) -> None:
        super().__init__(text)
        self.code = code


@dataclass(frozen=True)
class Client:
    client_id: str
    name: str
    redirects: tuple[str, ...]


@dataclass(frozen=True)
class Code:
    client_id: str
    name: str
    redirect: str
    challenge: str
    audience: str
    expires: float


# ------------------------------------------------------------ encryption for this Windows user (DPAPI)
class _Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_char))]


def _dpapi(function: str, data: bytes) -> bytes:
    buffer = ctypes.create_string_buffer(data, len(data))
    given, got = _Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), _Blob()
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    no_window = 1                       # CRYPTPROTECT_UI_FORBIDDEN
    if not getattr(crypt32, function)(ctypes.byref(given), None, None, None, None, no_window, ctypes.byref(got)):
        raise OSError(ctypes.get_last_error(), function + " failed")
    try:
        return ctypes.string_at(got.data, got.size)
    finally:
        free = ctypes.WinDLL("kernel32").LocalFree
        free.argtypes = [ctypes.c_void_p]
        free(ctypes.cast(got.data, ctypes.c_void_p))


def protect(text: str) -> str:
    return base64.b64encode(_dpapi("CryptProtectData", text.encode("utf-8"))).decode("ascii")


def unprotect(text: str) -> str:
    return _dpapi("CryptUnprotectData", base64.b64decode(text)).decode("utf-8")


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _same(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


# ------------------------------------------------------------ what a client may register
def redirect_ok(uri: object) -> bool:
    """https to a named host, or http to this computer itself (a program running here)."""
    if not isinstance(uri, str) or len(uri) > LONGEST_URI or not uri.isascii() or not uri.isprintable() or " " in uri:
        return False
    try:
        u = urllib.parse.urlsplit(uri)
        host = u.hostname or ""
        _port = u.port
    except ValueError:
        return False
    if "#" in uri or "\\" in uri or "@" in u.netloc or not host:
        return False
    return u.scheme == "https" or (u.scheme == "http" and host in ("127.0.0.1", "localhost", "::1"))


def client_name(raw: object) -> str:
    """The name a client gives itself, as one short printable line."""
    text = "".join(c for c in raw if c.isprintable()) if isinstance(raw, str) else ""
    return " ".join(text.split())[:60] or "An AI agent"


def client_from(doc: dict[str, Any], client_id: str) -> Client:
    raw = doc.get("redirect_uris")
    uris: list[Any] = list(raw) if jsonio.is_array(raw) else []
    if not uris or len(uris) > MOST_REDIRECTS or not all(redirect_ok(u) for u in uris):
        raise AuthError("invalid_redirect_uri", "redirect_uris: 1 to %d https addresses (or http on 127.0.0.1)."
                        % MOST_REDIRECTS)
    return Client(client_id, client_name(doc.get("client_name")), tuple(str(u) for u in uris))


class Access:
    """The key, the grants and the codes of one Uncle Farmer. Safe to use from several threads."""

    def __init__(self, path: str | None = None, clock: Callable[[], float] = time.time) -> None:
        self.path = path or os.path.join(paths.PROFILES, FILE_NAME)
        self.clock = clock
        self.lock = threading.RLock()
        self.codes: dict[str, Code] = {}            # by hash; in memory only, single use
        self.spent: dict[str, tuple[str, float]] = {}        # a used code's hash -> its grant, while the code would have lived
        self.key, self.signing, self.grants = self._load()

    # -------------------------------------------------------------------------------- the file
    def _load(self) -> tuple[str, str, list[dict[str, Any]]]:
        """What the file holds. One that is only out of reach for now raises OSError: a new key in its place
        would sign everybody out."""
        try:
            data = jsonio.read_object(self.path)
        except (FileNotFoundError, ValueError):
            data = {}
        try:
            key, signing = unprotect(str(data["key"])), unprotect(str(data["signing"]))
            raw = data.get("grants")
            rows: list[Any] = list(raw) if jsonio.is_array(raw) else []
            grants = [g for g in rows if jsonio.is_object(g)
                      and all(isinstance(g.get(k), str) for k in ("id", "client_id", "name", "aud", "access", "refresh", "prev"))
                      and all(isinstance(g.get(k), (int, float)) for k in ("access_until", "until", "prev_until", "made"))]
            if key and signing:
                return key, signing, grants
        except (OSError, ValueError, KeyError):
            pass                        # none yet, or another Windows user's: a new key, and nobody signed in
        key, signing = secrets.token_hex(16), secrets.token_hex(32)
        self._save(key, signing, [])
        return key, signing, []

    def _save(self, key: str, signing: str, grants: list[dict[str, Any]]) -> None:
        jsonio.save(self.path, {"key": protect(key), "signing": protect(signing), "grants": grants})

    def _keep(self, grants: list[dict[str, Any]]) -> None:
        """These grants from now on: on disk first, so a failed save changes nothing."""
        self._save(self.key, self.signing, grants)
        self.grants = grants

    def _live(self) -> list[dict[str, Any]]:
        now = self.clock()
        return [g for g in self.grants if g["until"] > now]

    # -------------------------------------------------------------------------------- the player's side
    def connected(self) -> list[tuple[str, float]]:
        """(name, when it signed in) of each agent that is signed in."""
        with self.lock:
            return [(str(g["name"]), float(g["made"])) for g in self._live()]

    def reset(self) -> None:
        """Every agent out, and a new access key: the old one no longer opens anything."""
        with self.lock:
            key = secrets.token_hex(16)
            self._save(key, self.signing, [])
            self.key, self.grants = key, []
            self.codes, self.spent = {}, {}

    def key_ok(self, given: str) -> bool:
        with self.lock:
            return _same(given.strip(), self.key)

    # -------------------------------------------------------------------------------- clients
    def register(self, doc: dict[str, Any]) -> Client:
        """A client's registration (RFC 7591). Its id is the registration itself, signed."""
        c = client_from(doc, "")
        body = _b64(json.dumps([c.name, list(c.redirects)], ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        return Client("uf1.%s.%s" % (body, self._sign(body)), c.name, c.redirects)

    def _sign(self, body: str) -> str:
        return _b64(hmac.new(self.signing.encode("ascii"), body.encode("ascii"), hashlib.sha256).digest())

    def client(self, client_id: str) -> Client | None:
        """The client a registered id stands for, or None for an id this Uncle Farmer didn't give."""
        parts = client_id.split(".")
        if len(parts) != 3 or parts[0] != "uf1" or not client_id.isascii() or not _same(parts[2], self._sign(parts[1])):
            return None
        name, uris = cast("tuple[str, list[str]]", json.loads(base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4))))
        return Client(client_id, name, tuple(uris))

    # -------------------------------------------------------------------------------- tokens
    def new_code(self, client: Client, redirect: str, challenge: str, audience: str) -> str:
        code = secrets.token_urlsafe(32)
        now = self.clock()
        with self.lock:
            self.codes = {h: c for h, c in self.codes.items() if c.expires > now}
            self.codes[_hash(code)] = Code(client.client_id, client.name, redirect, challenge, audience, now + CODE_SECONDS)
        return code

    def redeem(self, code: str, client_id: str, redirect: str, verifier: str) -> dict[str, Any]:
        """The tokens for a code. A code that comes a second time was copied: what it gave is taken back."""
        now, h = self.clock(), _hash(code)
        with self.lock:
            self.spent = {k: v for k, v in self.spent.items() if v[1] > now}
            if h in self.spent:
                self._keep([g for g in self.grants if g["id"] != self.spent[h][0]])
                raise AuthError("invalid_grant", "This code was used before.")
            c = self.codes.pop(h, None)
            if c is None or c.expires <= now:
                raise AuthError("invalid_grant", "This code isn't known or has expired.")
            challenge = _b64(hashlib.sha256(verifier.encode("utf-8")).digest())
            if not 43 <= len(verifier) <= 128 or not _same(challenge, c.challenge):
                raise AuthError("invalid_grant", "code_verifier doesn't match.")
            if not _same(client_id, c.client_id) or not _same(redirect, c.redirect):
                raise AuthError("invalid_grant", "client_id or redirect_uri isn't the one the code was given to.")
            grant: dict[str, Any] = {"id": secrets.token_hex(8), "client_id": c.client_id, "name": c.name,
                                     "aud": c.audience, "made": now, "prev": "", "prev_until": 0.0}
            self.spent[h] = (str(grant["id"]), c.expires)
            return self._issue(grant, "")

    def refresh(self, token: str, client_id: str) -> dict[str, Any]:
        now, h = self.clock(), _hash(token)
        with self.lock:
            if any(_same(token.partition(".")[0], str(g["id"])) and h not in (g["refresh"], g["prev"]) for g in self._live()):
                self._keep([x for x in self.grants if x["id"] != token.partition(".")[0]])      # a copy, long since replaced
            g = next((g for g in self._live() if h in (g["refresh"], g["prev"])), None)
            if g is None or not _same(client_id, str(g["client_id"])):
                raise AuthError("invalid_grant", "This refresh token isn't known or has expired.")
            if h == g["prev"] and g["prev_until"] <= now:       # an old one again: somebody has a copy
                self._keep([x for x in self.grants if x["id"] != g["id"]])
                raise AuthError("invalid_grant", "This refresh token was used before.")
            return self._issue(g, h)

    def _issue(self, grant: dict[str, Any], used: str) -> dict[str, Any]:
        """New tokens for a grant (used: the hash of the refresh token they were asked with)."""
        now = self.clock()
        access, refresh = secrets.token_urlsafe(32), "%s.%s" % (grant["id"], secrets.token_urlsafe(32))
        repeated = bool(used) and used == grant["prev"]         # asked again: its grace doesn't start over
        new = dict(grant, access=_hash(access), access_until=now + ACCESS_SECONDS, refresh=_hash(refresh),
                   until=now + REFRESH_SECONDS, prev=used,
                   prev_until=grant["prev_until"] if repeated else now + REFRESH_GRACE)
        others = [g for g in self._live() if g["id"] != grant["id"]]
        self._keep([*others[-(MOST_GRANTS - 1):], new])
        return {"access_token": access, "token_type": "Bearer", "expires_in": ACCESS_SECONDS, "refresh_token": refresh}

    def revoke(self, token: str) -> None:
        h = _hash(token)
        with self.lock:
            left = [g for g in self.grants if h not in (g["access"], g["refresh"])]
            if len(left) != len(self.grants):
                self._keep(left)

    def who(self, token: str, audience: str) -> str | None:
        """The name of whoever this bearer token lets in at this address, or None."""
        if self.key_ok(token):
            return KEY_CLIENT
        now, h = self.clock(), _hash(token)
        with self.lock:
            g = next((g for g in self.grants if _same(h, str(g["access"]))), None)
        if g is None or g["access_until"] <= now or g["aud"] != audience:
            return None
        return str(g["name"])


_shared: dict[str, Access] = {}
_shared_lock = threading.Lock()


def shared() -> Access:
    """The one Access of this program: Settings and the listening server see the same key and grants."""
    path = os.path.join(paths.PROFILES, FILE_NAME)
    with _shared_lock:
        if path not in _shared:
            _shared[path] = Access(path)
        return _shared[path]
