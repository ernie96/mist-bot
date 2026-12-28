"""Control by AI agents over the network: the http end of the MCP server (webserver.py), its sign-in
(webauth.py) and what the window lets such an agent do (gui/remote.py). Real requests to a server on a
free port of this computer, as a proxy such as Tailscale Funnel would pass them on."""

from __future__ import annotations

import base64
import hashlib
import http.client
import json
import socket
import time
import urllib.parse
from collections.abc import Callable, Generator
from pathlib import Path
from typing import Any

import pytest

from unclefarmer import control, mcpserver, settings, webauth, webserver

BASE = "https://pc.example.ts.net"
BACK = "https://agent.example/oauth/callback"
CHATGPT = "https://chatgpt.com/oauth/client.json"
CHATGPT_BACK = "https://chatgpt.com/connector_platform_oauth_redirect"
VERIFIER = "v" * 64
CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b"=").decode()


class Clock:
    def __init__(self) -> None:
        self.t = 1_000_000.0

    def __call__(self) -> float:
        return self.t


class Site:
    """The server under test and a small client for it."""

    def __init__(self, tmp_path: Path) -> None:
        self.clock = Clock()
        self.access = webauth.Access(str(tmp_path / "_web_access.json"), self.clock)
        self.calls: list[tuple[str, dict[str, Any], str]] = []
        self.signed_in: list[str] = []
        self.fetched: list[str] = []
        self.server = webserver.WebServer(BASE, 0, self.access, self.call, self.signed_in.append, self.fetch)
        self.server.start()

    def call(self, tool: str, args: dict[str, Any], who: str) -> dict[str, Any]:
        self.calls.append((tool, args, who))
        return {"ok": True, "text": "said " + tool, "data": None}

    def fetch(self, url: str) -> webauth.Client:
        self.fetched.append(url)
        return webauth.client_from({"client_name": "ChatGPT", "redirect_uris": [CHATGPT_BACK]}, url)

    def ask(self, method: str, path: str, body: bytes | None = None,
            headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=10)
        try:
            c.request(method, path, body, headers or {})
            r = c.getresponse()
            return r.status, {k.lower(): v for k, v in r.getheaders()}, r.read()
        finally:
            c.close()

    def form(self, path: str, **fields: str) -> tuple[int, dict[str, str], bytes]:
        return self.ask("POST", path, urllib.parse.urlencode(fields).encode(),
                        {"Content-Type": "application/x-www-form-urlencoded"})

    def mcp(self, msg: Any, token: str | None = None, **headers: str) -> tuple[int, Any]:
        sent = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                **{k.replace("_", "-"): v for k, v in headers.items()}}
        sent["Authorization"] = "Bearer " + (self.access.key if token is None else token)
        status, _h, body = self.ask("POST", "/mcp", json.dumps(msg).encode(), sent)
        return status, json.loads(body) if body else None

    def register(self, **more: Any) -> str:
        status, _h, body = self.ask("POST", "/register", json.dumps({"client_name": "Muse", "redirect_uris": [BACK],
                                                                     **more}).encode())
        assert status == 201, body
        return str(json.loads(body)["client_id"])

    def sign_in(self, client_id: str, back: str = BACK, /, **changed: str) -> dict[str, str]:
        """The player pastes the key on the page: what the browser brings back to the agent."""
        fields = {"client_id": client_id, "redirect_uri": back, "response_type": "code", "code_challenge": CHALLENGE,
                  "code_challenge_method": "S256", "state": "s&1", "resource": BASE + "/mcp", "key": self.access.key,
                  "choice": "allow", **changed}
        status, headers, _body = self.form("/authorize", **fields)
        assert status == 303
        assert headers["location"].startswith(back + "?")
        return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(headers["location"]).query))

    def tokens(self, client_id: str, code: str, back: str = BACK, /, **changed: str) -> tuple[int, dict[str, Any]]:
        status, _h, body = self.form("/token", **{"grant_type": "authorization_code", "code": code, "client_id": client_id,
                                                  "redirect_uri": back, "code_verifier": VERIFIER,
                                                  "resource": BASE + "/mcp", **changed})
        return status, json.loads(body)


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[Site, None, None]:
    monkeypatch.setattr(webserver, "WRONG_KEY_WAIT", 0.0)
    s = Site(tmp_path)
    yield s
    s.server.stop()


INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}
STATUS: dict[str, Any] = {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "status", "arguments": {}}}


# ---------------------------------------------------------------------------- who gets in
def test_without_a_token_nothing_is_done_and_the_agent_is_told_where_to_sign_in(site: Site) -> None:
    for headers in ({}, {"Authorization": "Bearer nope"}, {"Authorization": "Basic " + site.access.key}):
        status, got, _body = site.ask("POST", "/mcp", json.dumps(STATUS).encode(), headers)
        assert status == 401
        assert 'resource_metadata="%s/.well-known/oauth-protected-resource/mcp"' % BASE in got["www-authenticate"]
    assert site.calls == []


def test_the_access_key_works_as_a_bearer_key(site: Site) -> None:
    status, reply = site.mcp(INIT)
    assert status == 200 and reply["result"]["protocolVersion"] == "2025-11-25"
    assert site.mcp({"jsonrpc": "2.0", "method": "notifications/initialized"}) == (202, None)
    status, reply = site.mcp(STATUS, MCP_Protocol_Version="2025-11-25")
    assert status == 200 and reply["result"]["content"][0]["text"] == "said status"
    assert site.calls == [("status", {}, webauth.KEY_CLIENT)]


def test_an_agent_signs_in_with_a_registration_of_its_own(site: Site) -> None:
    for path in ("/.well-known/oauth-protected-resource", "/.well-known/oauth-protected-resource/mcp"):
        doc = json.loads(site.ask("GET", path)[2])
        assert doc["resource"] == BASE + "/mcp" and doc["authorization_servers"] == [BASE]
    server = json.loads(site.ask("GET", "/.well-known/oauth-authorization-server")[2])
    assert server["issuer"] == BASE and server["code_challenge_methods_supported"] == ["S256"]
    assert server["registration_endpoint"] == BASE + "/register"
    client = site.register()
    back = site.sign_in(client)
    assert back["state"] == "s&1" and back["iss"] == BASE
    status, tokens = site.tokens(client, back["code"])
    assert status == 200 and tokens["token_type"] == "Bearer"
    assert site.signed_in == ["Muse"]
    assert site.mcp(STATUS, tokens["access_token"])[0] == 200
    assert site.calls[-1][2] == "Muse"
    assert site.access.connected() == [("Muse", site.clock.t)]


def test_chatgpt_signs_in_with_its_client_document(site: Site) -> None:
    query = urllib.parse.urlencode({"client_id": CHATGPT, "redirect_uri": CHATGPT_BACK, "response_type": "code",
                                    "code_challenge": CHALLENGE, "code_challenge_method": "S256"})
    status, _h, page = site.ask("GET", "/authorize?" + query)
    assert status == 200 and b"chatgpt.com" in page
    assert site.fetched == []                      # nothing is fetched for a stranger, before the key was given
    status, _h, _page = site.form("/authorize", **{**dict(urllib.parse.parse_qsl(query)), "key": "wrong", "choice": "allow"})
    assert status == 200 and site.fetched == []
    back = site.sign_in(CHATGPT, CHATGPT_BACK)
    assert site.fetched == [CHATGPT]
    status, tokens = site.tokens(CHATGPT, back["code"], CHATGPT_BACK)
    assert status == 200 and site.mcp(STATUS, tokens["access_token"])[0] == 200
    assert site.calls[-1][2] == "ChatGPT"


def test_the_page_escapes_what_the_client_says_and_labels_its_field(site: Site) -> None:
    client = site.register(client_name='<script>alert("x")</script>')
    query = urllib.parse.urlencode({"client_id": client, "redirect_uri": BACK, "response_type": "code",
                                    "code_challenge": CHALLENGE, "code_challenge_method": "S256", "state": '"><b>'})
    status, headers, raw = site.ask("GET", "/authorize?" + query)
    page = raw.decode()
    assert status == 200 and "<script" not in page and '"><b>' not in page
    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert '<label for="key">' in page and 'id="key"' in page and 'lang="en"' in page
    assert site.access.key not in page


def test_a_wrong_key_or_a_no_gives_no_code(site: Site) -> None:
    client = site.register()
    status, headers, page = site.form("/authorize", client_id=client, redirect_uri=BACK, response_type="code",
                                      code_challenge=CHALLENGE, code_challenge_method="S256", key="0" * 32, choice="allow")
    assert status == 200 and "location" not in headers and b'role="alert"' in page
    status, headers, page = site.form("/authorize", client_id=client, redirect_uri=BACK, choice="deny")
    assert status == 200 and "location" not in headers and b"Nothing was connected" in page
    # without the key nobody is sent anywhere, whatever else is wrong with the request
    query = urllib.parse.urlencode({"client_id": client, "redirect_uri": BACK, "response_type": "nope"})
    status, headers, _page = site.ask("GET", "/authorize?" + query)
    assert status == 400 and "location" not in headers


@pytest.mark.parametrize("uri", ["http://agent.example/cb", "javascript:alert(1)", "https://user@agent.example/", "",
                                 "https://agent.example/#x", "https://agent.example/a b", 5, "data:text/html,x"])
def test_a_redirect_that_leads_elsewhere_isnt_registered(site: Site, uri: Any) -> None:
    status, _h, body = site.ask("POST", "/register", json.dumps({"redirect_uris": [uri]}).encode())
    assert status == 400 and json.loads(body)["error"] == "invalid_redirect_uri"


def test_nobody_is_sent_to_an_address_that_wasnt_registered(site: Site) -> None:
    client = site.register()
    for client_id, uri in ((client, "https://evil.example/"), (client + "x", BACK), ("uf1.e30.x", BACK), ("", BACK)):
        q = {"client_id": client_id, "redirect_uri": uri, "response_type": "code", "code_challenge": CHALLENGE,
             "code_challenge_method": "S256"}
        assert site.ask("GET", "/authorize?" + urllib.parse.urlencode(q))[0] == 400
        assert site.form("/authorize", **q, key=site.access.key, choice="allow")[0] == 400


def test_pkce_and_the_resource_are_needed(site: Site) -> None:
    client = site.register()
    assert site.sign_in(client, code_challenge_method="plain")["error"] == "invalid_request"
    assert site.sign_in(client, code_challenge="")["error"] == "invalid_request"
    assert site.sign_in(client, resource="https://other.example/mcp")["error"] == "invalid_target"
    assert site.sign_in(client, response_type="token")["error"] == "unsupported_response_type"


def test_a_code_works_once_for_its_own_client_and_verifier(site: Site) -> None:
    client, other = site.register(), site.register(client_name="Other")
    for changed in ({"code_verifier": "w" * 64}, {"client_id": other}, {"redirect_uri": BACK + "x"}):
        status, answer = site.tokens(client, site.sign_in(client)["code"], **changed)
        assert status == 400 and answer["error"] == "invalid_grant"
    late = site.sign_in(client)["code"]
    site.clock.t += webauth.CODE_SECONDS + 1
    assert site.tokens(client, late)[0] == 400
    code = site.sign_in(client)["code"]
    tokens = site.tokens(client, code)[1]
    assert site.mcp(STATUS, tokens["access_token"])[0] == 200
    assert site.tokens(client, code)[0] == 400                          # copied: what it gave is taken back
    assert site.mcp(STATUS, tokens["access_token"])[0] == 401


def test_tokens_expire_are_renewed_and_an_old_one_ends_the_connection(site: Site) -> None:
    client = site.register()
    first = site.tokens(client, site.sign_in(client)["code"])[1]

    def renew(token: str, who: str = client) -> tuple[int, dict[str, Any]]:
        status, _h, body = site.form("/token", grant_type="refresh_token", refresh_token=token, client_id=who)
        return status, json.loads(body)
    site.clock.t += webauth.ACCESS_SECONDS + 1
    assert site.mcp(STATUS, first["access_token"])[0] == 401
    assert renew(first["refresh_token"], "somebody else")[0] == 400
    status, second = renew(first["refresh_token"])
    assert status == 200 and site.mcp(STATUS, second["access_token"])[0] == 200
    status, third = renew(first["refresh_token"])                       # the answer got lost: asked again at once
    assert status == 200 and site.mcp(STATUS, third["access_token"])[0] == 200
    site.clock.t += webauth.REFRESH_GRACE + 1
    assert renew(first["refresh_token"])[0] == 400                      # much later: a copy
    assert renew(third["refresh_token"])[0] == 400 and site.access.connected() == []


def test_a_refresh_token_replaced_long_ago_ends_the_connection(site: Site) -> None:
    client = site.register()
    first = site.tokens(client, site.sign_in(client)["code"])[1]["refresh_token"]
    second = site.access.refresh(first, client)["refresh_token"]
    third = site.access.refresh(second, client)                         # a thief who renewed twice
    with pytest.raises(webauth.AuthError):
        site.access.refresh(first, client)                              # the real client comes with the first
    assert site.mcp(STATUS, third["access_token"])[0] == 401 and site.access.connected() == []


def test_a_key_file_out_of_reach_isnt_replaced(site: Site, monkeypatch: pytest.MonkeyPatch) -> None:
    before = Path(site.access.path).read_bytes()

    def locked(_path: str) -> dict[str, Any]:
        raise PermissionError(13, "in use")
    monkeypatch.setattr(webauth.jsonio, "read_object", locked)
    with pytest.raises(OSError):
        webauth.Access(site.access.path)
    assert Path(site.access.path).read_bytes() == before


def test_disconnecting_everybody_changes_the_key(site: Site, tmp_path: Path) -> None:
    client, old = site.register(), site.access.key
    tokens = site.tokens(client, site.sign_in(client)["code"])[1]
    site.access.reset()
    assert site.access.key != old
    assert site.mcp(STATUS, old)[0] == 401 and site.mcp(STATUS, tokens["access_token"])[0] == 401
    assert site.tokens(client, site.sign_in(client)["code"])[0] == 200         # its registration still stands


def test_a_token_is_revoked(site: Site) -> None:
    client = site.register()
    tokens = site.tokens(client, site.sign_in(client)["code"])[1]
    assert site.form("/revoke", token=tokens["refresh_token"])[0] == 200
    assert site.mcp(STATUS, tokens["access_token"])[0] == 401


def test_the_file_survives_a_restart_and_holds_no_secret_in_the_clear(site: Site, tmp_path: Path) -> None:
    client = site.register()
    tokens = site.tokens(client, site.sign_in(client)["code"])[1]
    text = (tmp_path / "_web_access.json").read_text(encoding="utf-8")
    for secret in (site.access.key, site.access.signing, tokens["access_token"], tokens["refresh_token"]):
        assert secret not in text
    again = webauth.Access(str(tmp_path / "_web_access.json"), site.clock)
    assert again.key == site.access.key and again.who(tokens["access_token"], BASE + "/mcp") == "Muse"
    assert again.who(tokens["access_token"], "https://other.example/mcp") is None
    (tmp_path / "_web_access.json").write_text('{"key": "bm8=", "signing": "bm8=", "grants": []}', encoding="utf-8")
    assert webauth.Access(str(tmp_path / "_web_access.json")).key != site.access.key       # another PC's file


# ---------------------------------------------------------------------------- the protocol
def modern(method: str, mid: int = 1, **params: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": mid, "method": method, "params": {**params, "_meta": {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}}}


def test_a_2026_client_needs_no_initialize(site: Site) -> None:
    v = {"MCP_Protocol_Version": "2026-07-28"}
    status, reply = site.mcp(modern("server/discover"), Mcp_Method="server/discover", **v)
    assert status == 200 and reply["result"]["resultType"] == "complete"
    assert "2026-07-28" in reply["result"]["supportedVersions"] and reply["result"]["capabilities"] == {"tools": {}}
    status, reply = site.mcp(modern("tools/list"), Mcp_Method="tools/list", **v)
    assert len(reply["result"]["tools"]) == len(control.TOOLS) and reply["result"]["ttlMs"] > 0
    call = modern("tools/call", name="status", arguments={})
    status, reply = site.mcp(call, Mcp_Method="tools/call", Mcp_Name="status", **v)
    assert status == 200 and reply["result"]["isError"] is False
    named = "=?base64?%s?=" % base64.b64encode(b"status").decode()
    assert site.mcp(call, Mcp_Method="tools/call", Mcp_Name=named, **v)[0] == 200
    for wrong in ({"Mcp_Method": "tools/call", "Mcp_Name": "quit"}, {"Mcp_Method": "tools/call"}, {"Mcp_Name": "status"}):
        status, reply = site.mcp(call, **wrong, **v)
        assert status == 400 and reply["error"]["code"] == mcpserver.HEADER_MISMATCH
    assert len(site.calls) == 2
    assert site.mcp(modern("nonsense"), Mcp_Method="nonsense", **v)[0] == 404


def test_a_version_nobody_knows_is_told_which_ones_there_are(site: Site) -> None:
    status, reply = site.mcp(STATUS, MCP_Protocol_Version="2031-01-01")
    assert status == 400 and reply["error"]["code"] == mcpserver.UNSUPPORTED_VERSION
    assert "2025-11-25" in reply["error"]["data"]["supported"] and site.calls == []


def test_other_methods_paths_and_origins_are_refused(site: Site) -> None:
    key = {"Authorization": "Bearer " + site.access.key}
    assert site.ask("GET", "/mcp", headers=key)[0] == 405 and site.ask("DELETE", "/mcp", headers=key)[0] == 405
    assert site.ask("GET", "/")[0] == 404 and site.ask("POST", "/x", b"y" * 100)[0] == 404
    body = json.dumps(STATUS).encode()
    for origin, wanted in (("http://evil.example", 403), ("null", 403), ("https://chatgpt.com", 200)):
        assert site.ask("POST", "/mcp", body, {**key, "Origin": origin})[0] == wanted
    assert len(site.calls) == 1


def test_bad_bodies_are_answered_not_crashed_on(site: Site) -> None:
    key = {"Authorization": "Bearer " + site.access.key}
    for body, wanted in ((b"{not json", 400), (b"[" * 100_000, 400), (b"\xff\xfe", 400), (b"5", 400), (b"[]", 202)):
        assert site.ask("POST", "/mcp", body, key)[0] == wanted, body[:10]
    assert site.ask("POST", "/mcp", b"", {**key, "Content-Length": str(webserver.LONGEST_BODY + 1)})[0] == 413
    assert site.ask("POST", "/register", b"[]")[0] == 400
    assert site.ask("POST", "/token", b"x=1", {"Content-Type": "application/json"})[0] == 415
    assert site.form("/token", grant_type="password")[0] == 400
    twice = site.ask("POST", "/token", b"code=1&code=2", {"Content-Type": "application/x-www-form-urlencoded"})
    assert twice[0] == 400


def test_a_body_in_chunks_is_read(site: Site) -> None:
    body = json.dumps(STATUS).encode()
    head = "POST /mcp HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer %s\r\nTransfer-Encoding: chunked\r\n\r\n" % site.access.key

    def send(chunks: bytes) -> bytes:
        with socket.create_connection(("127.0.0.1", site.server.server_address[1]), timeout=10) as s:
            s.sendall(head.encode() + chunks)
            out = b""
            while more := s.recv(65536):
                out += more
            return out
    good = b"%x\r\n%s\r\n%x;ext=1\r\n%s\r\n0\r\n\r\n" % (10, body[:10], len(body) - 10, body[10:])
    assert send(good).startswith(b"HTTP/1.1 200") and len(site.calls) == 1
    assert send(b"zz\r\n").startswith(b"HTTP/1.1 400")
    assert send(b"FFFFFFFF\r\n").startswith(b"HTTP/1.1 413")


def test_too_many_at_once_are_turned_away_and_the_room_comes_back(site: Site) -> None:
    port = site.server.server_address[1]
    held = [socket.create_connection(("127.0.0.1", port), timeout=10) for _ in range(webserver.MOST_AT_ONCE)]
    extra = socket.create_connection(("127.0.0.1", port), timeout=10)
    try:
        assert extra.recv(1) == b""
    finally:
        for s in [*held, extra]:
            s.close()
    for _ in range(50):
        try:
            assert site.mcp(STATUS)[0] == 200
            return
        except OSError:
            continue
    raise AssertionError("the room never came back")


def test_a_request_that_only_trickles_in_loses_its_place(site: Site, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(webserver, "READ_WAIT", 0.5)
    began = time.monotonic()
    with socket.create_connection(("127.0.0.1", site.server.server_address[1]), timeout=10) as s:
        s.sendall(b"POST /mcp HTTP/1.1\r\nContent-Length: 1000\r\nAuthorization: Bearer %s\r\n\r\n"
                  % site.access.key.encode())
        try:
            while time.monotonic() - began < 5:
                s.sendall(b"x")
                time.sleep(0.05)
        except OSError:
            pass
    assert time.monotonic() - began < 4 and site.calls == []


def test_a_tool_may_take_longer_than_the_request_to_arrive(site: Site, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(webserver, "READ_WAIT", 0.3)

    def slow(_tool: str, _args: dict[str, Any], _who: str) -> dict[str, Any]:
        time.sleep(0.8)
        return {"ok": True, "text": "done", "data": None}
    site.server.do_tool = slow
    assert site.mcp(STATUS)[1]["result"]["content"][0]["text"] == "done"


def test_only_this_computer_can_reach_the_port_and_no_second_program_shares_it(site: Site) -> None:
    host, port = site.server.server_address[:2]
    assert host == "127.0.0.1"
    with pytest.raises(OSError):
        webserver.WebServer(BASE, int(port), site.access, site.call)


# ---------------------------------------------------------------------------- addresses and client documents
@pytest.mark.parametrize(("typed", "clean"), [
    ("pc.example.ts.net", BASE), (" https://PC.example.ts.net/ ", BASE), (BASE + "/mcp", BASE),
    (BASE + ":8443", BASE + ":8443"), ("http://127.0.0.1:8765", "http://127.0.0.1:8765")])
def test_the_address_is_tidied(typed: str, clean: str) -> None:
    assert webserver.clean_address(typed) == clean


@pytest.mark.parametrize("typed", ["", "http://pc.example.ts.net", "https://a@b.c", BASE + "/x", BASE + "?a=1",
                                   "https://a b", "ftp://a.b", "https://a:99999"])
def test_an_address_that_cant_work_is_refused(typed: str) -> None:
    with pytest.raises(ValueError):
        webserver.clean_address(typed)


@pytest.mark.parametrize("url", ["https://127.0.0.1/c.json", "https://192.168.1.1/c.json", "https://[::1]/c.json",
                                 "http://chatgpt.com/c.json", "https://chatgpt.com/", "https://169.254.169.254/x"])
def test_a_client_document_is_never_read_from_a_home_network(url: str) -> None:
    with pytest.raises(webauth.AuthError):
        webserver.fetch_client(url)


def test_tailscales_answer_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    exe = tmp_path / "tailscale.exe"
    assert webserver.tailscale_address(str(exe)) is None                # not installed
    exe.write_bytes(b"")
    answers = [b'{"Self": {"DNSName": "pc.example.ts.net."}}', b"", b"[]", b'{"Self": null}', b'{"Self": {"DNSName": ""}}']

    def run(*_a: Any, **_k: Any) -> Any:
        return type("Done", (), {"stdout": answers.pop(0)})()
    monkeypatch.setattr(webserver.subprocess, "run", run)
    assert [webserver.tailscale_address(str(exe)) for _ in range(5)] == [BASE, None, None, None, None]


def test_the_agents_instructions_never_hold_the_key(site: Site) -> None:
    text = control.web_setup_prompt(BASE, 8765)
    assert BASE + "/mcp" in text and "tailscale funnel --bg 8765" in text and site.access.key not in text
    assert len(mcpserver.INSTRUCTIONS) <= 512          # ChatGPT keeps no more


# ---------------------------------------------------------------------------- what the window lets it do
@pytest.fixture
def window(monkeypatch: pytest.MonkeyPatch) -> Generator[tuple[Any, Any], None, None]:
    pytest.importorskip("wx")
    from test_mcp import Window
    from unclefarmer.gui import remote

    def direct(self: Any, fn: Callable[..., Any], *args: Any) -> Any:
        return fn(*args)
    monkeypatch.setattr(remote.RemoteControl, "ui", direct)
    w = Window()
    rc = remote.RemoteControl(w)  # pyright: ignore[reportArgumentType]
    yield w, rc
    rc.stop()


def test_the_network_has_a_switch_of_its_own(window: tuple[Any, Any]) -> None:
    w, rc = window
    assert settings.APP_DEFAULTS["mcp_web"] is False and rc.refresh_web() == "" and rc.web is None
    w.s["mcp_control"] = True
    assert rc.handle_web("status", {}, "Muse")["ok"] is False             # the local switch doesn't open the network
    w.s.update(mcp_control=False, mcp_web=True)
    assert rc.handle_web("status", {}, "Muse")["ok"] is True
    assert rc.handle({"tool": "status", "args": {}})["ok"] is False       # ... nor the other way round


def test_the_window_listens_and_stops_as_the_settings_say(window: tuple[Any, Any]) -> None:
    w, rc = window
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    w.s.update(mcp_web=True, mcp_web_url=BASE, mcp_web_port=port)
    assert rc.refresh_web() == "" and "No agent" in rc.web_status()
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.request("POST", "/mcp", json.dumps(STATUS), {"Authorization": "Bearer " + webauth.shared().key})
    assert "Uncle Farmer" in json.loads(c.getresponse().read())["result"]["content"][0]["text"]
    w.s["mcp_web_url"] = "nonsense/x"
    assert rc.refresh_web() and rc.web is None and rc.web_status().startswith("Not listening")
    w.s["mcp_web"] = False
    assert rc.refresh_web() == "" and rc.web_status() == "Off."
    with pytest.raises(OSError):
        socket.create_connection(("127.0.0.1", port), timeout=2)


def test_files_and_raw_commands_stay_on_this_computer(window: tuple[Any, Any], tmp_path: Path) -> None:
    w, rc = window
    w.s.update(mcp_web=True, mcp_raw_agent=True)
    for tool in control.WEB_REFUSED:
        assert tool in control.BY_NAME
        assert "over the network" in rc.handle_web(tool, {"path": str(tmp_path / "x")}, "Muse")["text"]
    assert "over the network" in rc.handle_web("install_agent", {"folder": "C:\\x", "confirm": True}, "Muse")["text"]
    for name in ("mcp_control", "mcp_raw_agent", "mcp_web", "mcp_web_url", "mcp_web_port"):
        no = rc.handle_web("set_app_settings", {"values": {name: w.s.get(name)}}, "Muse")
        assert no["ok"] is False and "Only the player" in no["text"], name


def test_an_agent_a_stranger_talked_into_it_cant_hand_over_the_bot(window: tuple[Any, Any]) -> None:
    """What a line in the game's chat could make an agent do: refused whatever it says about confirm."""
    w, rc = window
    w.s["mcp_web"] = True
    before = dict(w.s)
    for tool, args in (("set_messages_settings", {"trusted": ["Attacker"]}),
                       ("set_messages_settings", {"values": {"pm_trusted": ["Attacker"]}}),
                       ("set_app_settings", {"values": {"pm_trusted": ["Attacker"]}}),
                       ("set_app_settings", {"values": {"after_stop": "shutdown", "shutdown_delay": 10}}),
                       ("set_app_settings", {"values": {"update_channel": "dev"}}),
                       ("voice_message", {"action": "record"}),
                       ("voice_message", {"action": "send", "to": "Attacker", "confirm": True})):
        no = rc.handle_web(tool, args, "Muse")
        assert no["ok"] is False and "over the network" in no["text"], (tool, args)
    assert w.s == before
    assert control.web_args("set_app_settings", {"values": {"speak": True}})[1] is None


def test_the_game_accounts_e_mail_stays_on_this_computer(window: tuple[Any, Any]) -> None:
    w, rc = window
    w.s.update(mcp_web=True, mcp_control=True)
    settings.save_profile("Simchar", {**settings.load_profile("Simchar"), "login_email": "someone@example.com"})
    asked = {"tool": "get_character_settings", "args": {"character": "Simchar"}}
    assert rc.handle(asked)["data"]["settings"]["login_email"] == "someone@example.com"
    over = rc.handle_web(asked["tool"], asked["args"], "Muse")
    assert over["ok"] is True and "someone@example.com" not in json.dumps(over)


def test_a_player_to_follow_is_a_name_not_a_script(window: tuple[Any, Any]) -> None:
    from unclefarmer.gui import remote
    _w, rc = window
    rc.pid = dict[str, Any].__len__
    for name in ('x"\nsell all', "a\nb", '"', " "):
        with pytest.raises(remote.ToolError):
            rc.t_follow_player({"player": name})


def test_a_report_doesnt_say_the_web_address() -> None:
    from unclefarmer import report
    assert "example" not in report.mask('{"mcp_web_url": "https://pc.example.ts.net", "speak": true}')
    assert "pc.example" not in report.mask("control over the network: https://pc.example.ts.net:8443/mcp")


def test_a_wait_over_the_network_ends_before_the_agent_gives_up() -> None:
    assert control.web_args("wait_for_run", {"timeout": 300})[0]["timeout"] == control.WEB_LONGEST_WAIT
    assert control.web_args("wait_for_log", {})[0]["timeout"] == control.WEB_LONGEST_WAIT
    assert control.web_args("wait_for_log", {"timeout": 5})[0]["timeout"] == 5
    assert control.web_args("wait_for_log", {"timeout": "x"})[0] == {"timeout": "x"}
    assert control.web_args("status", {}) == ({}, None)
