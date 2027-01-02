"""The open window's end of control by other programs (control.py; `UncleFarmer.exe --mcp` is the
other end). A thread listens on the named pipe; each connection gets a thread that reads requests and
answers them. A tool that touches the window or the runs is done on the window's thread, as if the
player had done it, and never opens a message box: what a box would have asked, the tool's own
arguments say (confirm, replace). Settings, Control turns it on; it is off by default.

The answers are for the program calling the tools, so they are English only.
"""

from __future__ import annotations

import datetime as dt
import os
import threading
import time
from collections.abc import Callable
from multiprocessing import AuthenticationError
from multiprocessing.connection import Connection, Listener
from typing import TYPE_CHECKING, Any, TypeVar

import wx
from pydantic import ValidationError

from .. import (__version__, applog, chat, control, gameinstall, jsonio, messages, nearby, paths, schedule, settings,
                silencer, speech, stats, updater, webserver)
from ..engine import dungeon, logout, lost, plan as plans, script, uses
from ..errors import carry_on
from ..i18n import _
from ..link import AgentError, AgentLink, server_name
from . import agentfix

if TYPE_CHECKING:
    from .main import MainFrame

T = TypeVar("T")
UI_WAIT = 30.0                      # seconds a tool waits for the window's thread
CONFIRMED = {"gem_maker", "gem_breaker", "potion_maker", "enhance", "chores", "gather", "dungeon", "lose_xp",
             "restock", "sell_collection", "sell_shards", "clean_bag",
             "buy_collection", "craft_equipment"}   # jobs that spend, sell or throw away
CHECKABLE = {"gem_maker", "gem_breaker", "potion_maker", "enhance", "chores", "bounties", "gather", "dungeon",
             "lose_xp", "buy_collection", "craft_equipment"}
CHANNEL_NUMBERS = {"global": 0, "map": 1, "nearby": 2, "gang": 3, "team": 4, "international": 5,
                   "private_channel": 6}
OFF_LIMITS = {"mcp_control", "mcp_raw_agent", "mcp_web", "mcp_web_url", "mcp_web_port"}     # only the player changes who may control the bot
# ... and, as upstream's MCP kept them out: where the game is started from (a program the bot runs)
APP_OFF_LIMITS = OFF_LIMITS | {"game_folder"}
CHARACTER_OFF_LIMITS = {"login_email"}            # the game account a character is logged in with
PM_CHOICES = {"pm_replies": ("running", "always", "never"), "pm_speak": ("never", "trusted", "everyone")}


class ToolError(Exception):
    """What went wrong, said to the calling program."""


Result = tuple[str, Any]            # (text for the caller, data or None)


class RemoteControl:
    def __init__(self, window: MainFrame) -> None:
        self.w = window
        self.halt = threading.Event()
        self.listener: Listener | None = None
        self.web: webserver.WebServer | None = None
        self.web_problem = ""           # why the network side isn't listening, for Settings

    # ---------------------------------------------------------------------------- the pipe
    def start(self) -> None:
        try:
            secret = control.new_secret()
        except OSError as e:
            applog.bootup.problem("control by other programs: couldn't write the secret: %s" % e)
            return
        threading.Thread(target=self._listen, args=(secret,), daemon=True, name="unclefarmer-control").start()

    def stop(self) -> None:
        self.halt.set()
        self.stop_web()

    # ---------------------------------------------------------------------------- over the network
    def stop_web(self) -> None:
        web, self.web = self.web, None
        if web is not None:
            web.stop()

    def refresh_web(self) -> str:
        """Listen for agents on the network as the settings say now. Returns why it couldn't, or ""."""
        self.stop_web()
        self.web_problem = ""
        if not self.w.s.get("mcp_web"):
            return ""
        try:
            base = webserver.clean_address(str(self.w.s.get("mcp_web_url") or ""))
            self.web = webserver.start(base, int(self.w.s.get("mcp_web_port") or webserver.DEFAULT_PORT),
                                       self.handle_web, self._signed_in)
        except (OSError, OverflowError, ValueError) as e:
            applog.write("control over the network: not listening: %s" % e)
            self.web_problem = str(e)
        return self.web_problem

    def web_status(self) -> str:
        """How it goes now, for Settings."""
        if self.web_problem:
            return _("Not listening: {why}", why=self.web_problem)
        if self.web is None:
            return _("Off.")
        rows = self.web.access.connected()
        if not rows:
            return _("Listening. No agent is connected.")
        return _("Listening. Connected: {agents}.", agents=", ".join(
            _("{name} (since {date})", name=name, date=time.strftime("%Y-%m-%d", time.localtime(made))) for name, made in rows))

    def _signed_in(self, name: str) -> None:
        def tell() -> None:
            if not self.w.destroyed:
                text = _("{name} can now control Uncle Farmer.", name=name)
                self.w.on_log(text)
                self.w.say(text)
        try:
            wx.CallAfter(tell)
        except RuntimeError:            # the app is closing
            pass

    def handle_web(self, tool: str, args: dict[str, Any], who: str) -> dict[str, Any]:
        """A tool called by an agent on the network (who: the name it signed in with)."""
        if not self.w.s.get("mcp_web"):
            return {"ok": False, "text": control.WEB_NOT_ALLOWED}
        args, refused = control.web_args(tool, args)
        if refused:
            return {"ok": False, "text": refused}
        answer = self.do({"tool": tool, "args": args}, who)
        data: Any = answer.get("data")
        if tool == "get_character_settings" and jsonio.is_object(data) and jsonio.is_object(data.get("settings")):
            kept = {k: v for k, v in data["settings"].items() if k not in CHARACTER_OFF_LIMITS}
            answer = dict(answer, data=dict(data, settings=kept))       # the account's e-mail stays here
        return answer

    def _listen(self, secret: bytes) -> None:
        try:
            self.listener = Listener(control.pipe_name(), family="AF_PIPE", authkey=secret)
        except OSError as e:
            applog.write("control by other programs: the pipe couldn't be opened: %s" % e)
            return
        while not self.halt.is_set():
            try:
                conn = self.listener.accept()
            except (AuthenticationError, OSError, EOFError):
                self.halt.wait(0.2)         # a program without the secret, or one that went away;
                continue                    # never a busy loop if the pipe keeps failing
            threading.Thread(target=self._serve, args=(conn,), daemon=True, name="unclefarmer-control-client").start()

    def _serve(self, conn: Connection) -> None:
        with conn:
            while not self.halt.is_set():
                try:
                    req = control.receive(conn)
                except (EOFError, OSError, ValueError):
                    return
                try:
                    control.send(conn, self.handle(req))
                except (OSError, ValueError):
                    return

    def handle(self, req: Any) -> dict[str, Any]:
        """One request {"tool", "args"} -> {"ok", "text", "data"}."""
        if not jsonio.is_object(req) or not isinstance(req.get("tool"), str):
            return {"ok": False, "text": "A request is {\"tool\": name, \"args\": {...}}."}
        if req["tool"] == "hello":
            return {"ok": bool(self.w.s.get("mcp_control")), "text": "" if self.w.s.get("mcp_control")
                    else control.NOT_ALLOWED, "data": {"version": __version__}}
        if not self.w.s.get("mcp_control"):
            return {"ok": False, "text": control.NOT_ALLOWED}
        return self.do(req, "another program")

    def do(self, req: dict[str, Any], who: str) -> dict[str, Any]:
        """A request that is allowed. who: whose it is, for the log."""
        if self.w.destroyed:
            return {"ok": False, "text": "Uncle Farmer is closing."}
        tool = control.BY_NAME.get(req["tool"])
        if tool is None:
            return {"ok": False, "text": "There is no tool called %s." % req["tool"]}
        raw_args = req.get("args")
        if raw_args is not None and not jsonio.is_object(raw_args):
            return {"ok": False, "text": "args is an object: {\"name\": value, ...}."}
        args: dict[str, Any] = raw_args if jsonio.is_object(raw_args) else {}
        wrong = control.check_args(tool, args)
        if wrong:
            return {"ok": False, "text": wrong}
        if tool.kind == control.RISKY and "confirm" in tool.properties and args.get("confirm") is not True \
                and "confirm" in tool.required:
            return {"ok": False, "text": "%s needs confirm=true. Ask the player first." % tool.name}
        missing = [r for r in tool.required if args.get(r) in (None, "")]
        if missing:
            return {"ok": False, "text": "%s needs: %s." % (tool.name, ", ".join(missing))}
        try:
            text, data = getattr(self, "t_" + tool.name)(args)
        except ToolError as e:
            return {"ok": False, "text": str(e)}
        except Exception as e:          # a tool's bug must not end the connection
            carry_on(e, "a control tool (%s)" % tool.name)
            return {"ok": False, "text": "%s failed: %s" % (tool.name, e)}
        applog.write("control by %s: %s" % (who, tool.name))
        return {"ok": True, "text": text, "data": data}

    # ---------------------------------------------------------------------------- helpers
    def ui(self, fn: Callable[..., T], *args: Any) -> T:
        """fn on the window's thread, its result (or its exception) back here."""
        if threading.current_thread() is threading.main_thread():
            return fn(*args)
        box: list[Any] = []
        done = threading.Event()
        gate = threading.Lock()
        state = {"late": False, "begun": False}

        def go() -> None:
            with gate:                  # given up on: the caller was told it failed, so it never runs late
                if state["late"]:
                    return
                state["begun"] = True
            try:
                box.append((True, fn(*args)))
            except BaseException as e:
                box.append((False, e))
            finally:
                done.set()
        wx.CallAfter(go)
        if not done.wait(UI_WAIT):
            with gate:
                state["late"] = not state["begun"]
            if state["late"]:
                raise ToolError("Uncle Farmer's window didn't answer within %d s (a window of its own may be open "
                                "and waiting for the player); nothing was done." % UI_WAIT)
            if not done.wait(UI_WAIT):  # it began just now: give it as long again
                raise ToolError("It started but hasn't finished within %d s: read_log says how it goes."
                                % (2 * UI_WAIT))
        if not box:
            raise ToolError("Uncle Farmer's window didn't answer.")
        ok, value = box[0]
        if not ok:
            raise value
        return value

    def games(self) -> list[tuple[int, str | None, str | None]]:
        return self.ui(lambda: list(self.w.games))

    def pid(self, args: dict[str, Any]) -> int:
        """The game asked for: a pid, a character's name, or the only open game."""
        games = self.games()
        want = args.get("game")
        if want is None or want == "":
            if len(games) == 1:
                return games[0][0]
            if not games:
                raise ToolError("No game with the agent is open. Start Mist World (see agent_status).")
            raise ToolError("Several games are open: name one (game = pid or character). %s" % self.games_text(games))
        if isinstance(want, int) or (isinstance(want, str) and want.strip().isdigit()):
            pid = int(want)
            if any(g[0] == pid for g in games):
                return pid
            raise ToolError("No open game has pid %d. %s" % (pid, self.games_text(games)))
        text = str(want).strip().lower()
        for pid, name, _where in games:
            if name and text in (name.lower(), settings.profile_display(name).lower(),
                                 settings.profile_name(name).lower()):
                return pid
        raise ToolError("No open game is logged in as %s. %s" % (want, self.games_text(games)))

    @staticmethod
    def games_text(games: list[tuple[int, str | None, str | None]]) -> str:
        if not games:
            return "No game is open."
        return "Open games: " + "; ".join("%d (%s)" % (pid, settings.profile_display(name) if name else "not logged in")
                                          for pid, name, _w in games)

    def character(self, args: dict[str, Any], need: bool = True) -> str:
        """A character's profile key: named (profile, display or plain name) or the given/only game's."""
        want = args.get("character")
        if want:
            text = str(want).strip().lower()
            for key in settings.profiles():
                if text in (key.lower(), settings.profile_display(key).lower(), settings.profile_name(key).lower()):
                    return key
            raise ToolError("No character called %s has settings. list_characters names them." % want)
        pid = self.pid(args)
        name = self.ui(self.w.character, pid)
        if not name:
            raise ToolError("Game %d has no character logged in yet." % pid)
        return name

    def run_on(self, pid: int) -> Any:
        return self.ui(lambda: self.w.runs.get(pid))

    def need_idle(self, pid: int) -> None:
        if self.run_on(pid) is not None:
            raise ToolError("A bot is running on game %d: stop it first." % pid)

    def item(self, name: str, kind: str | None) -> tuple[str, str]:
        from ..engine import triggers
        if kind == "tool":
            if name not in dict(triggers.TOOLS):
                raise ToolError("tool is one of: %s" % ", ".join(job for job, _w in triggers.TOOLS))
            return "tool", name
        if kind == "trigger":
            if name not in triggers.STAGES:
                raise ToolError("A trigger list is before or after.")
            return "trigger", name
        items: list[tuple[str, str]] = [("plan", n) for n in plans.names()] + \
                                       [("script", n) for n in plans.script_names()]
        found = [it for it in items if it[1].lower() == name.strip().lower() and (kind is None or it[0] == kind)]
        if not found:
            raise ToolError("No %s called %s. list_plans names them." % (kind or "plan or script", name))
        return found[0]

    def events(self, after: int, pid: int | None = None, important: bool = False) -> list[dict[str, Any]]:
        with self.w.event_lock:
            rows = [e for e in self.w.events if e["n"] > after]
        if pid is not None:
            rows = [e for e in rows if e.get("pid") in (pid, None)]
        if important:
            rows = [e for e in rows if e["spoken"]]
        return rows

    # ---------------------------------------------------------------------------- looking
    def t_status(self, args: dict[str, Any]) -> Result:
        games = self.t_list_games({})[1]
        waiting = self.ui(self.waiting_scripts)
        folder = self.w.s.get("game_folder", "")
        data = {"version": __version__, "games": games, "plans": len(plans.names()),
                "scripts": len(plans.script_names()), "agent": gameinstall.status(folder),
                "game_folder": folder, "raw_agent_commands": bool(self.w.s.get("mcp_raw_agent")),
                "last_log_line": self.w.event_seq, "waiting_for_a_game": waiting}
        lines = ["Uncle Farmer %s. Agent: %s." % (__version__, data["agent"]), self.games_text(
            [(g["pid"], g["profile"], g["map"]) for g in games])]
        for g in games:
            if g["running"]:
                lines.append("%s: %s%s - %s" % (g["character"], g["running"], " (paused)" if g["paused"] else "",
                                                 g["activity"]))
            elif g["waits_to_log_in"]:
                lines.append("Game %d waits to log back in: %s" % (g["pid"], g["waits_to_log_in"]))
        lines += ["%s waits for %s's game to open" % (row["script"], row["character"])
                  for row in waiting]
        return "\n".join(lines), data

    def waiting_scripts(self) -> list[dict[str, str]]:
        """UI thread: the scripts the player started whose character's game is still being opened."""
        from .mainparts.runs import login_starts
        return [{"character": settings.profile_display(key), "script": wait.item[1]}
                for key, wait in login_starts(self.w).items()]

    def wait_left(self, pid: int) -> int | None:
        """Minutes left of a wait with the character logged out, or None (UI thread)."""
        until = logout.waiting(self.w.waiting_bot(pid))
        return None if until is None else max(1, int((until - self.w.clock.time()) / 60 + 0.99))

    def t_list_games(self, args: dict[str, Any]) -> Result:
        def read() -> list[dict[str, Any]]:
            if args.get("refresh"):
                self.w.refresh_games()
            out: list[dict[str, Any]] = []
            for pid, name, where in self.w.games:
                run = self.w.runs.get(pid)
                out.append({"pid": pid, "profile": name, "character": settings.profile_display(name) if name else None,
                            "server": settings.profile_server(name) if name else None, "map": where,
                            "running": run.title if run else None, "kind": getattr(run, "kind", None) if run else None,
                            "paused": self.w.is_paused(pid), "activity": self.w.last_line.get(pid, ""),
                            "logged_out_minutes_left": self.wait_left(pid),
                            "waits_to_log_in": logout.account_held(self.w.waiting_bot(pid))})
            return out
        games = self.ui(read)
        return self.games_text([(g["pid"], g["profile"], g["map"]) for g in games]), games

    def t_game_state(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        part = str(args.get("part") or "summary")
        if part not in ("summary", *control.MEM_PARTS):
            raise ToolError("part is summary or one of: %s" % ", ".join(control.MEM_PARTS))
        try:
            with AgentLink(pid=pid, timeout=10) as a:
                s = a.json("mem" if part in ("summary", "all") else "mem " + part)
                server = server_name(a)
        except (AgentError, OSError, ValueError) as e:
            raise ToolError("The game didn't answer: %s" % e) from e
        if s is None or (part == "summary" and not jsonio.is_object(s)):
            raise ToolError("The game's answer wasn't a reading.")
        if part != "summary":
            return "Game %d, %s." % (pid, part), s
        return self.summary(pid, s, server)

    @staticmethod
    def summary(pid: int, s: dict[str, Any], server: str) -> Result:
        raw_me, raw_map, raw_ents = s.get("self"), s.get("map"), s.get("entities")
        me: dict[str, Any] = raw_me if jsonio.is_object(raw_me) else {}
        where: dict[str, Any] = raw_map if jsonio.is_object(raw_map) else {}
        if not me.get("name"):
            return "Game %d: no character is logged in." % pid, {"pid": pid, "logged_in": False}
        sheet: dict[str, Any] = me.get("sheet") or {}
        vit: dict[str, Any] = me.get("vitals") or {}
        x, y = float(me.get("x", 0)), float(me.get("y", 0))
        ents: list[Any] = raw_ents if jsonio.is_array(raw_ents) else []
        monsters: list[dict[str, Any]] = []
        for e in ents:
            if jsonio.is_object(e) and e.get("kind") == "monster":
                d = ((float(e.get("x", 0)) - x) ** 2 + (float(e.get("y", 0)) - y) ** 2) ** 0.5
                monsters.append({"id": e.get("id"), "name": e.get("name"), "distance": round(d, 1),
                                 "hp": e.get("hp"), "maxhp": e.get("maxhp")})
        monsters.sort(key=lambda m: m["distance"])
        data = {"pid": pid, "logged_in": True, "character": me.get("name"), "server": server,
                "map": where.get("name"), "map_id": where.get("id"), "x": round(x, 1), "y": round(y, 1),
                "hp": me.get("hp"), "maxhp": me.get("maxhp"),
                "mp": vit.get("mp") if vit.get("mp", -1) >= 0 else sheet.get("mp"), "maxmp": sheet.get("maxmp"),
                "level": sheet.get("level"), "xp_needed": sheet.get("xp_needed"),
                "bag_load": sheet.get("load"), "bag_max": sheet.get("maxload"),
                "drop_seconds_left": sheet.get("drop_seconds"), "pet": nearby.pet_text(s),
                "players": nearby.players_text(s), "monsters": monsters[:25]}
        text = "%s on %s at %d, %d. HP %s/%s. Pet: %s. Players: %s. Monsters in view: %d." % (
            data["character"], data["map"], int(x), int(y), data["hp"], data["maxhp"], data["pet"], data["players"],
            len(monsters))
        return text, data

    def t_read_log(self, args: dict[str, Any]) -> Result:
        limit = max(1, min(500, int(args.get("limit") or 100)))
        pid = self.pid(args) if args.get("game") not in (None, "") else None
        rows = self.events(int(args.get("after") or 0), pid, bool(args.get("important_only")))[-limit:]
        return "\n".join("%d  %s" % (e["n"], e["line"]) for e in rows) or "No new lines.", rows

    def t_wait_for_log(self, args: dict[str, Any]) -> Result:
        after = int(args.get("after") or 0)
        want = str(args.get("contains") or "").lower()
        pid = self.pid(args) if args.get("game") not in (None, "") else None
        end = time.monotonic() + max(1, min(control.LONGEST_WAIT, int(args.get("timeout") or 30)))
        while True:
            rows = self.events(after, pid)
            hit = [e for e in rows if not want or want in e["line"].lower()]
            if hit or time.monotonic() >= end:
                break
            with self.w.event_lock:
                self.w.event_lock.wait(min(1.0, max(0.0, end - time.monotonic())))
        if not hit:
            return "Nothing new within the time given.", []
        return "\n".join("%d  %s" % (e["n"], e["line"]) for e in rows[-200:]), rows[-200:]

    def t_list_plans(self, args: dict[str, Any]) -> Result:
        out: list[dict[str, Any]] = []
        for name in plans.names():
            try:
                summary = self.w.item_text(("plan", name)).strip().splitlines()
            except (OSError, ValueError):
                summary = []
            out.append({"type": "plan", "name": name, "script": "\n".join(summary)})
        out += [{"type": "script", "name": n} for n in plans.script_names()]
        return "Plans: %s. Scripts: %s." % (", ".join(plans.names()) or "none",
                                            ", ".join(plans.script_names()) or "none"), out

    def t_read_plan(self, args: dict[str, Any]) -> Result:
        name = self.item(str(args["name"]), "plan")[1]
        p = plans.load(name)
        return plans.to_script(p), p

    def t_read_script(self, args: dict[str, Any]) -> Result:
        name = self.item(str(args["name"]), "script")[1]
        with open(plans.script_path(name), encoding="utf-8") as f:
            text = f.read()
        return text, {"name": name, "text": text}

    def t_script_reference(self, args: dict[str, Any]) -> Result:
        guide = os.path.join(paths.DOCS, "SCRIPTING.md")
        try:
            with open(guide, encoding="utf-8") as f:
                more = f.read()
        except OSError:
            more = ""
        text = "SCRIPT COMMANDS\n%s\n\nTRUSTED PLAYERS' PRIVATE-MESSAGE COMMANDS\n%s\n\nSCRIPT GUIDE\n%s" % (
            script.__doc__ or "", messages.__doc__ or "", more)
        return text, {"commands": list(script.COMMANDS)}

    def t_check_script(self, args: dict[str, Any]) -> Result:
        problem = script.check(str(args.get("text") or ""))
        return problem or "No problems found.", {"ok": problem is None, "problem": problem}

    def t_list_characters(self, args: dict[str, Any]) -> Result:
        rows = [{"profile": k, "character": settings.profile_display(k), "name": settings.profile_name(k),
                 "server": settings.profile_server(k)} for k in settings.profiles()]
        return ", ".join(r["character"] for r in rows) or "No character has settings yet.", rows

    def t_get_character_settings(self, args: dict[str, Any]) -> Result:
        key = self.character(args)
        data = settings.load_profile(key)
        keys = args.get("keys")
        if jsonio.is_array(keys):
            data = {k: data.get(k) for k in keys if isinstance(k, str)}
        out: dict[str, Any] = {"character": settings.profile_display(key), "profile": key, "settings": data}
        if args.get("schema"):
            out["schema"] = settings.Profile.model_json_schema()
            out["defaults"] = settings.PROFILE_DEFAULTS
        return "Settings of %s (%d values)." % (settings.profile_display(key), len(data)), out

    def t_get_app_settings(self, args: dict[str, Any]) -> Result:
        data = dict(self.ui(lambda: dict(self.w.s)))
        keys = args.get("keys")
        if jsonio.is_array(keys):
            data = {k: data.get(k) for k in keys if isinstance(k, str)}
        out: dict[str, Any] = {"settings": data}
        if args.get("schema"):
            out["schema"] = settings.AppSettings.model_json_schema()
            out["defaults"] = settings.APP_DEFAULTS
        return "Uncle Farmer's settings (%d values)." % len(data), out

    def t_list_schedules(self, args: dict[str, Any]) -> Result:
        def read() -> list[dict[str, Any]]:
            now = self.w.now()
            out: list[dict[str, Any]] = []
            for s in self.w.scheduler.items:
                due = schedule.next_due(s, now)
                row = {k: v for k, v in s.items() if k != "history" or args.get("history")}
                row["next"] = schedule.stamp(due) if due else None
                row["when"] = schedule.describe_when(s)
                out.append(row)
            return out
        rows = self.ui(read)
        return "\n".join("%s: %s for %s, %s, %s" % (r["id"], r["item"], r["character"], r["when"],
                                                     "on" if r["enabled"] else "off") for r in rows) \
            or "No schedules.", rows

    def t_results(self, args: dict[str, Any]) -> Result:
        # results are kept per settings key (stats.file_of), so read by the key, show the display name
        key = self.character(args)
        name = settings.profile_display(key) or key
        period = str(args.get("period") or "run")
        kind = stats.FARMING if (args.get("kind") or "farming") == "farming" else stats.TOOL
        if period not in control.PERIODS:
            raise ToolError("period is one of: %s" % ", ".join(control.PERIODS))
        tally = self.ui(self.w.live_tally, key)
        live: list[dict[str, Any]] = [r for r in tally.results() if r["kind"] == kind] if tally else []
        now = time.time()
        until: float | None = None
        if period == "run":
            if live:
                return self.report(kind, live[-1:], "%s, this run (running)" % name)
            past = stats.runs(key, kind=kind)
            if not past:
                return "%s: no runs yet." % name, []
            return self.report(kind, [r for r in past if r["start"] == past[-1]["start"]], "%s, last run" % name)
        if period in ("today", "yesterday", "day"):
            today = dt.date.fromtimestamp(now).isoformat()
            day = {"today": today, "yesterday": (dt.date.fromtimestamp(now) - dt.timedelta(days=1)).isoformat()}.get(
                period) or str(args.get("day") or "")
            try:
                since, until = stats.day_bounds(day)
            except (ValueError, TypeError) as e:
                raise ToolError("day is YYYY-MM-DD (result_days lists them).") from e
            if day != today:
                live = []
            label = day
        else:
            since = {"week": now - 7 * 86400, "month": now - 30 * 86400, "all": None}[period]
            label = period
        results = stats.runs(key, since, kind=kind, until=until) + live
        if not results:
            return "%s, %s: no runs." % (name, label), []
        return self.report(kind, results, "%s, %s" % (name, label))

    @staticmethod
    def report(kind: str, results: list[dict[str, Any]], title: str) -> Result:
        if kind == stats.FARMING:
            r = stats.add_up(results) if len(results) > 1 else results[-1]
            return stats.report(r, title), r
        return stats.report_tools(results, title), results

    def t_result_days(self, args: dict[str, Any]) -> Result:
        days = stats.days(self.character(args), kind=None)
        return ", ".join(days) or "No results yet.", days

    def feed(self, pid: int) -> chat.Feed:
        f = self.ui(lambda: self.w.chats.get(pid))
        if f is None or f.unsupported:
            raise ToolError("Chat isn't ready in game %d (a game needs the newer agent: restart it)." % pid)
        return f

    def t_read_chat(self, args: dict[str, Any]) -> Result:
        f = self.feed(self.pid(args))
        channel = str(args.get("channel") or "all").lower()
        limit = max(1, min(500, int(args.get("limit") or 100)))
        if channel == "all":
            rows = list(f.lines)
        elif channel in ("private", "notice"):
            rows = list(f.buffer(chat.PRIVATE if channel == "private" else chat.NOTICE))
        elif channel in CHANNEL_NUMBERS:
            rows = list(f.buffer(str(CHANNEL_NUMBERS[channel])))
        elif chat.is_room(channel):
            rows = list(f.buffer(channel))
        else:
            raise ToolError("channel is all, private, notice, a room's key from chat_rooms, or one of: %s"
                            % ", ".join(CHANNEL_NUMBERS))
        rows = rows[-limit:]
        return "\n".join("%s %s: %s" % (chat.place_of(r), r.get("name"), r.get("text"))
                         for r in rows) or "No chat lines.", rows

    def t_chat_rooms(self, args: dict[str, Any]) -> Result:
        f = self.feed(self.pid(args))
        up = set(f.current_rooms.values())
        rows = [{"key": k, "name": f.room_label(k), "up_in_game": k in up} for k in f.rooms()]
        if not rows:
            return "No rooms seen yet (they need agent 79 or newer, and the game to show them).", rows
        return ", ".join("%s (%s)%s" % (r["name"], r["key"], ", up" if r["up_in_game"] else "") for r in rows), rows

    def t_read_conversations(self, args: dict[str, Any]) -> Result:
        rows = self.feed(self.pid(args)).conversations()

        def said(r: dict[str, Any]) -> str:
            # a name from an earlier session may belong to someone else now: send to the id
            tag = ", name from an earlier session: reply by id" if r.get("kept") else ""
            return "%s (id %s%s)" % (r.get("name"), r.get("id") or "?", tag)
        return ", ".join(said(r) for r in rows) or "No private conversations.", rows

    def t_get_messages_settings(self, args: dict[str, Any]) -> Result:
        cfg = messages.config()
        data = {"trusted": list(self.w.s.get("pm_trusted", [])), "replies": messages.replies(),
                "goodbyes": messages.goodbyes(), "settings": cfg}
        return "Trusted: %s." % (", ".join(map(str, data["trusted"])) or "nobody"), data

    def t_get_sound_silencer(self, args: dict[str, Any]) -> Result:
        rows = silencer.load()
        return "%d sounds, %d muted." % (len(rows), sum(1 for r in rows if r.get("muted"))), rows

    def t_agent_status(self, args: dict[str, Any]) -> Result:
        folder = self.w.s.get("game_folder", "")
        stale = gameinstall.stale_games()
        data = {"folder": folder, "is_game_folder": gameinstall.is_game_folder(folder),
                "status": gameinstall.status(folder), "games_without_this_agent": [p for p, _v in stale]}
        return "Agent %s in %s; games without this version's agent: %d." % (
            data["status"], folder or "(no folder set)", len(stale)), data

    def t_check_for_updates(self, args: dict[str, Any]) -> Result:
        ch = updater.channel(self.w.s.get("update_channel"))
        try:
            rel = updater.latest(update_channel=ch)
        except updater.UpdateError as e:
            raise ToolError("Couldn't reach GitHub: %s" % e) from e
        mine = updater.installed_version()
        if rel is None:
            return "No release to see on the %s channel. This copy is %s." % (ch, mine), None
        newer = updater.is_newer(rel["version"], mine)
        return ("%s is out (this copy is %s)." % (rel["version"], mine) if newer else
                "%s is the newest; this copy is %s." % (rel["version"], mine)), {
            "newest": rel["version"], "installed": mine, "newer": newer, "notes": rel.get("notes")}

    # ---------------------------------------------------------------------------- doing
    def t_select_game(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)

        def pick() -> None:
            from .common import select_row
            pids = [g[0] for g in self.w.games]
            select_row(self.w.game_list, pids.index(pid))
            self.w.game_changed()
        self.ui(pick)
        return "Game %d is selected." % pid, None

    def t_start_plan(self, args: dict[str, Any]) -> Result:
        kind = args.get("type") if args.get("type") in ("plan", "script", "tool", "trigger") else None
        item = self.item(str(args["name"]), kind) if args.get("name") else None
        named = self.login_named(item)          # a script's `login` line: it runs in that character's game
        if named or (args.get("character") and args.get("game") in (None, "")):
            key = named or self.character({"character": args["character"]})
            self.need_free_account(key, args.get("confirm") is True)
            found, waiting = self.ui(self.game_for, key, self.pid(args) if args.get("game") not in (None, "") else None)
            if found is None:
                return "Waiting: %s. Call start_plan again in about 30 seconds." % (waiting or "no game yet"), {
                    "waiting": True}
            pid: int = found
            if item is None:
                last = settings.last_run_of(self.w.s, key)
                if not last:
                    raise ToolError("Which plan? %s has run nothing yet." % settings.profile_display(key))
                last_kind, _sep, last_name = last.partition(":")
                item = (last_kind, last_name)
            chosen = item
            answer = self.ui(lambda: self.w.start(pid, chosen, remote=True, profile=key))
        else:
            pid = self.pid(args)
            if item is not None:
                given = item
                answer = self.ui(lambda: self.w.start(pid, given, remote=True))
            else:
                answer = self.ui(lambda: self.w.start_bot(pid, None))
        run = self.run_on(pid)
        if run is None:
            raise ToolError(answer or "It didn't start.")
        return answer or "Started.", {"pid": pid, "running": run.title}

    def login_named(self, item: tuple[str, str] | None) -> str | None:
        """The character a script's `login` line names, by its settings key; None without one. Something wrong
        with the script is said by the start itself."""
        from .mainparts.runs import run_text_and_profile
        if item is None or item[0] != "script":
            return None
        _text, login, problem = run_text_and_profile(item, None)
        return login if login and not problem else None

    def game_for(self, key: str, picked: int | None) -> tuple[int | None, str]:
        """UI thread: the game to start this character in, opened when there is none: (pid, why it waits).
        picked: the game the call named, used when it is at the login screen."""
        from .mainparts.runs import signed_out_games, waiting_games
        if picked is not None:
            self.w.refresh_games()
            waits = waiting_games(self.w)
            there = [*(g[1] for g in self.w.games), *waits.values(), *(r.profile for r in self.w.runs.values())]
            if (picked in signed_out_games(self.w, key, waits)
                    and not any(settings.is_profile_of(name, key) for name in there)):
                return picked, ""
        return self.w.automatic_login_window(key)

    def need_free_account(self, key: str, anyway: bool) -> None:
        """The game lets an account in once on each server: logging this character in would put another one of
        its account out of the game. By hand the window asks Yes or No; here confirm=true is the Yes."""
        from .mainparts.runs import account_user
        if anyway:
            return

        def user() -> str | None:
            self.w.refresh_games()
            there = [*(g[1] for g in self.w.games), *(r.profile for r in self.w.runs.values())]
            if any(settings.is_profile_of(name, key) for name in there):
                return None                     # in a game already: no login comes of it
            return account_user(self.w, key)
        other = self.ui(user)
        if other:
            raise ToolError("%s is using the same account: logging %s in would put %s out of the game. Ask the "
                            "player, then call again with confirm=true." % (other, settings.profile_display(key), other))

    def t_stop(self, args: dict[str, Any]) -> Result:
        from .mainparts.runs import login_starts, stoppable_there
        pid = self.pid(args)
        if self.run_on(pid) is None:
            def end_waiting() -> str | None:
                # one in this game: a chain or transfer between two runs, a wait with no run, a look at a silent game
                if stoppable_there(self.w, pid):
                    self.w.stop(pid)
                    return ("Stopped what was waiting on game %d (a character chain, an arnebia transfer, a wait "
                            "logged out or a lost run)." % pid)
                if login_starts(self.w):
                    self.w.cancel_login_starts()
                    return "The script waiting for its character's game won't start."
                return None
            return self.ui(end_waiting) or "No bot is running on game %d." % pid, None
        self.ui(self.w.stop, pid)
        return "Stopping game %d's run (it ends the safe way; wait_for_run waits for it)." % pid, None

    def t_character_chain(self, args: dict[str, Any]) -> Result:
        """Run, Character chain: the saved rows, what is going, start on a game, stop."""
        from ..engine import chain
        action = str(args.get("action") or "status")
        if action not in control.CHAIN_ACTIONS:
            raise ToolError("action is status, start, stop, next or set.")
        if action == "start":
            pid = self.pid(args)
            return self.ui(self.w.start_chain, pid), {"pid": pid}
        if action == "stop":
            return ("Stopped the character chain." if self.ui(self.w.cancel_chain) else
                    "No character chain is going."), None
        if action == "next":
            pid = self.pid(args)
            answer = self.ui(self.w.chain_next, pid)
            if answer is None:
                raise ToolError("No character of a chain is farming on game %d." % pid)
            return answer, {"pid": pid}
        if action == "set":
            return self.set_chain(args)
        rows, end = chain.load()
        done = chain.done_today()

        def going() -> dict[str, Any] | None:
            st = getattr(self.w, "chain_state", None)
            if st is None:
                return None
            return {"pid": st.pid, "phase": st.phase,
                    "character": settings.profile_display(st.current.profile) if st.current else None}
        now = self.ui(going)
        listed: list[dict[str, Any]] = [{"character": settings.profile_display(r.profile), "profile": r.profile,
                                         "do": r.do, "plan": r.plan, "done_today": r.profile in done} for r in rows]
        data: dict[str, Any] = {"rows": listed, "end": end, "going": now}
        if not rows:
            return "The character chain is empty: the player sets it up in Run, Character chain.", data
        names = ", ".join(str(d["character"]) + (" (done today)" if d["done_today"] else "") for d in listed)
        state = ("Going on game %d: %s, %s." % (now["pid"], now["character"] or "between two characters",
                                                now["phase"] or "starting") if now else "Not going.")
        return "%d characters (%s); at the end: %s. %s" % (len(rows), names, end, state), data

    def set_chain(self, args: dict[str, Any]) -> Result:
        """character_chain action=set: the rows replaced, each checked as Run, Character chain's
        window would (a known character, a saved plan), as upstream's set_daily_chain did."""
        from ..engine import chain
        raw = args.get("rows")
        if not jsonio.is_array(raw) or not raw:
            raise ToolError("set needs rows: [{\"character\": ..., \"do\": \"plan\" or \"autopilot\", \"plan\": ...}].")
        if self.ui(lambda: getattr(self.w, "chain_state", None)) is not None:
            raise ToolError("A character chain is going: stop it before changing its rows.")
        rows: list[chain.Row] = []
        for r in raw:
            if not jsonio.is_object(r) or not isinstance(r.get("character"), str):
                raise ToolError("Each row has a character.")
            key = self.character({"character": r["character"]})
            do = r.get("do")
            if do == "plan":
                rows.append(chain.Row(key, "plan", self.item(str(r.get("plan") or ""), "plan")[1]))
            elif do == "autopilot":
                rows.append(chain.Row(key, "autopilot"))
            else:
                raise ToolError("A row's do is plan or autopilot.")
        if len({r.profile for r in rows}) != len(rows):
            raise ToolError("A character is in the chain once.")
        old_end = chain.load()[1]
        end = str(args.get("end") or old_end)
        chain.save(rows, end)
        names = ", ".join(settings.profile_display(r.profile) for r in rows)
        return "Saved the character chain: %s; at the end: %s." % (names, end), {
            "rows": [{"character": settings.profile_display(r.profile), "do": r.do, "plan": r.plan} for r in rows],
            "end": end}

    def t_arnebia_transfer(self, args: dict[str, Any]) -> Result:
        """Tools, Arnebia transfer: its settings and totals, start (spends: confirm), stop."""
        from ..engine import transfer
        action = str(args.get("action") or "status")
        if action not in control.JOB_ACTIONS:
            raise ToolError("action is status, start or stop.")
        if action == "start":
            if args.get("confirm") is not True:
                raise ToolError("The transfer spends the payer's arnebia (some is lost on the way): it needs "
                                "confirm=true. Ask the player first.")
            pid = self.pid(args)
            answer = self.ui(self.w.start_transfer, pid)
            if self.ui(lambda: getattr(self.w, "transfer_job", None)) is None:
                raise ToolError(answer)                 # (two servers, a bot going there, nothing set up)
            return answer, {"pid": pid}
        if action == "stop":
            return ("Stopped the arnebia transfer." if self.ui(self.w.cancel_transfer) else
                    "No arnebia transfer is going."), None
        cfg = transfer.load_settings()
        if not cfg["payer"] or not cfg["receiver"]:
            return "Not set up: the player chooses the payer and main character in Tools, Arnebia transfer.", cfg
        st = transfer.load_state(transfer.pair_key(cfg["payer"], cfg["receiver"]))
        job = self.ui(lambda: getattr(self.w, "transfer_job", None))
        data = {"payer": settings.profile_display(cfg["payer"]), "main": settings.profile_display(cfg["receiver"]),
                "spent": st.spent, "received": st.received, "pieces": st.pieces, "laps": st.laps,
                "over": st.over, "note": st.note, "going_on_game": job.pid if job else None,
                "half": job.side if job else None}
        text = "%s to %s: %d spent, %d received, %d pieces, %d laps%s. %s" % (
            data["payer"], data["main"], st.spent, st.received, st.pieces, st.laps,
            " (over: %s)" % st.note if st.over and st.note else (" (over)" if st.over else ""),
            "Going on game %d." % job.pid if job else "Not going.")
        return text, data

    def t_stop_all(self, args: dict[str, Any]) -> Result:
        self.ui(self.w.stop_all)
        return "Stopping every bot.", None

    def pause_to(self, args: dict[str, Any], paused: bool) -> Result:
        pid = self.pid(args)
        run = self.run_on(pid)
        if run is None or run.bot is None:
            raise ToolError("No bot is running on game %d." % pid)
        if run.bot.paused.is_set() != paused:
            self.ui(self.w.toggle_pause, pid)
        return ("Paused." if paused else "Going on."), None

    def t_pause(self, args: dict[str, Any]) -> Result:
        return self.pause_to(args, True)

    def t_resume(self, args: dict[str, Any]) -> Result:
        return self.pause_to(args, False)

    def t_log_out_for(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        raw = args.get("minutes")
        minutes = raw if isinstance(raw, int) and not isinstance(raw, bool) else 0
        if not 1 <= minutes <= logout.MOST_MINUTES:
            raise ToolError("minutes is 1 to %d." % logout.MOST_MINUTES)
        run = self.run_on(pid)
        if run is None or run.bot is None:
            raise ToolError("No bot is running on game %d: log_out_for waits in the middle of a run." % pid)
        if logout.waiting(run.bot) is not None:
            raise ToolError("Game %d is already logged out for a while." % pid)
        bot = run.bot

        def job(b: Any) -> None:
            logout.wait_out(b, minutes, "the AI assistant", b.log)
        bot.requests.put(job)
        return ("Game %d logs out at the run's next safe moment, for %d minutes, then back in. "
                "log_back_in_now ends it early." % (pid, minutes)), {"pid": pid, "minutes": minutes}

    def t_log_back_in_now(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        bot = self.ui(lambda: self.w.waiting_bot(pid))
        held = logout.account_held(bot)
        if held:            # never over another character of the account, as the button
            raise ToolError("Game %d still waits to log back in: %s. It logs in by itself once that is over." % (
                pid, held))
        if bot is None or not logout.cut_short(bot):
            raise ToolError("Game %d isn't logged out for a while." % pid)
        self.ui(self.w.sync_pause)
        return "Logging back in now.", None

    def errand(self, pid: int, text: str, title: str, walk: bool, expect: str | None = None,
               into_zones: bool = False) -> None:
        """expect: the character the job was prepared for (its settings were read); it starts only
        while that one is logged in on the game (as upstream's run_errand)."""
        problem = script.check(text)
        if problem:
            raise ToolError(problem)
        self.need_idle(pid)
        answer = self.ui(lambda: self.w.errand_on(pid, text, title, walk=walk, expect=expect, into_zones=into_zones))
        if answer:
            raise ToolError(answer)

    def t_run_script(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        text = str(args.get("text") or "")
        if not text.endswith("\n"):
            text += "\n"
        title = str(args.get("title") or "script from another program")
        risky = sorted({w for w in (line.split(None, 1)[0].lower() for line in text.splitlines() if line.strip())
                        if w in control.RISKY_COMMANDS})
        if risky and args.get("confirm") is not True:
            raise ToolError("This script spends, sells, throws away or sends (%s): it needs confirm=true. Ask the "
                            "player first." % ", ".join(risky))
        name = self.ui(self.w.character, pid)
        walk = args.get("mode") == "errand"
        if args.get("into_danger_zones") and not walk:
            raise ToolError("into_danger_zones is for mode=errand.")
        self.errand(pid, text, title, walk=walk, expect=name or None, into_zones=bool(args.get("into_danger_zones")))
        return "Started %s on game %d. read_log or wait_for_run follow it." % (title, pid), {"pid": pid}

    def t_run_tool(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        tool = str(args.get("tool") or "")
        if tool not in control.TOOL_NAMES:
            raise ToolError("tool is one of: %s" % ", ".join(control.TOOL_NAMES))
        check = bool(args.get("check_only"))
        if check and tool not in CHECKABLE:
            raise ToolError("%s has no check_only." % tool)
        if tool in CONFIRMED and not check and args.get("confirm") is not True:
            raise ToolError("%s spends, sells or throws away: it needs confirm=true. Ask the player first." % tool)
        name = self.ui(self.w.character, pid)
        publish = args.get("publish")
        if publish is not None and (tool != "construction_scan" or publish not in control.PUBLISH_KINDS):
            raise ToolError("publish is for construction_scan: announcement, broadcast or system.")
        if publish and args.get("confirm") is not True:
            raise ToolError("Publishing sends the report to the whole gang: it needs confirm=true. Ask the player first.")
        if tool == "dungeon" and not check:
            text = dungeon.script((settings.load_profile(name) if name else {}).get("dungeon") or {})
        elif publish:
            how = "publish" if args.get("publish_mode") == "publish" else "auto"
            text = "construction_scan %s=%s\n" % (how, publish)
        else:
            text = tool + (" check" if check else "") + "\n"
        self.errand(pid, text, "%s%s" % (tool.replace("_", " "), " check" if check else ""), walk=False,
                    expect=name or None)
        return "Started %s on game %d." % (text.strip().splitlines()[-1], pid), {"pid": pid}

    def t_market(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        action = str(args.get("action") or "")
        if action not in control.MARKET_ACTIONS:
            raise ToolError("action is scan, search, seller or buy.")
        if action == "buy":
            if not args.get("item") or not args.get("count") or not args.get("max"):
                raise ToolError("buy needs item, count and max (the most a unit may cost).")
            if not args.get("check") and args.get("confirm") is not True:
                raise ToolError("Buying spends gold coins: it needs confirm=true. Ask the player first.")
        text = self.market_line(action, args)
        self.errand(pid, text, "market %s" % action, walk=True)
        return "Started %s on game %d. wait_for_run, then market_results." % (text.strip(), pid), {"pid": pid}

    @staticmethod
    def market_line(action: str, args: dict[str, Any]) -> str:
        """The script's `market` line for the tool's arguments (script.py's _prep_market checks it)."""
        from ..engine import market
        words = ["market", action]
        if action == "buy" and args.get("check"):
            words.append("check")
        if action == "scan" and args.get("count_sellers"):
            words.append("sellers")
        if action == "seller":
            raw: object = args.get("sellers")
            given: list[object] = list(raw) if jsonio.is_array(raw) else []
            ids = [str(int(str(x))) for x in given if str(x).strip().isdigit()]
            if not ids:
                raise ToolError("seller needs seller IDs (sellers=[1234, 5678]).")
            words.append(",".join(ids))
        if action in ("search", "buy"):
            if args.get("item"):
                words.append('item="%s"' % str(args["item"]).replace('"', ""))
            if action == "search" and args.get("cheapest"):
                words.append("cheapest")
            keys = ("max", "pages", "count", "cap") if action == "buy" else ("max", "pages")
            words += ["%s=%d" % (k, int(args[k])) for k in keys if args.get(k) not in (None, "")]
            if args.get("category"):
                names = {market.category_name(c).lower(): market.category_name(c) for c, _n in market.CATEGORIES}
                cat = names.get(str(args["category"]).strip().lower())
                if cat is None:
                    raise ToolError("category is one of: %s" % ", ".join(sorted(names.values())))
                words.append('category="%s"' % cat)
        return " ".join(words) + "\n"

    def t_market_results(self, args: dict[str, Any]) -> Result:
        from ..engine import market
        pid = self.pid(args)
        status = market.read_file(market.job_file(market.STATUS_FILE, pid))
        limit = max(1, min(2000, int(args.get("limit") or 200)))
        lots: list[Any] = list(status.get("lots") or [])[:limit]
        data: dict[str, Any] = {"job": status.get("job"), "query": status.get("query"), "state": status.get("state"),
                                "summary": status.get("summary"), "pages": status.get("pages"), "lots": lots,
                                "categories": [market.category_name(c) for c, _n in market.CATEGORIES]}
        if args.get("list"):
            try:
                with AgentLink(pid=pid, timeout=5) as a:
                    server = server_name(a)
            except (AgentError, OSError):
                server = ""
            rows, head = market.load_list(server)
            data["list"] = {"made": head.get("made"), "shipped": head.get("shipped"),
                            "rows": [r.to_json() for r in rows]}
        if not status:
            return "No market job has run on game %d yet." % pid, data
        return "%s: %s (%d lots)." % (status.get("query") or status.get("job"), status.get("summary") or
                                       status.get("state"), len(lots)), data

    def t_start_autopilot(self, args: dict[str, Any]) -> Result:
        from ..engine import autopilot
        key = self.character(args)
        pid = self.pid(args) if args.get("game") not in (None, "") else None
        if pid is None:
            pid = next((g[0] for g in self.games() if g[1] and settings.same_character(g[1], key)), None) \
                or next((g[0] for g in self.games() if g[1] == key), None)
        if pid is None:
            raise ToolError("%s isn't logged in to a game (start_plan with character logs it in)." %
                            settings.profile_display(key))
        p = settings.load_profile(key)
        chosen = autopilot.choices(p)["plan"]
        kind, _sep, name = chosen.partition(":")
        text: str | None = None
        if kind == "plan" and name:
            try:
                text = plans.to_script(plans.load(name))
            except (OSError, ValueError):
                text = None
        try:
            item = autopilot.item_for(p, settings.profile_display(key), text)
        except OSError as e:
            raise ToolError("Couldn't write the day's script: %s" % e) from e
        if item is None:
            raise ToolError("The day farms with a plan and none is chosen: set autopilot_plan, or autopilot_farm=best.")
        found = pid
        answer = self.ui(lambda: self.w.start(found, item, remote=True, profile=key))
        if self.run_on(found) is None:
            raise ToolError(answer or "It didn't start.")
        return answer or "Started the day.", {"pid": found, "running": item}

    def t_keyboard_profiles(self, args: dict[str, Any]) -> Result:
        from ..engine import keyboard
        key = self.character(args)
        p = settings.load_profile(key)
        names = keyboard.names(p)
        return ", ".join(names) or "No Keyboard Manager profiles yet.", {
            "names": names, "profiles": p.get("keyboard_profiles", {})}

    def t_apply_keyboard_profile(self, args: dict[str, Any]) -> Result:
        from ..engine import keyboard
        pid = self.pid(args)
        name = str(args.get("name") or "")
        key = self.ui(self.w.character, pid)
        known = keyboard.names(settings.load_profile(key)) if key else []
        if keyboard.profile_name(name) not in known:
            raise ToolError("No Keyboard Manager profile called %s. Known: %s." % (name, ", ".join(known) or "none"))
        self.errand(pid, keyboard.command(name) + "\n", "keyboard profile %s" % name, walk=True)
        return "Applying %s on game %d." % (name, pid), {"pid": pid}

    def t_follow_player(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        name = str(args["player"]).strip()
        if not name or '"' in name or not name.isprintable():      # (it goes into a script line)
            raise ToolError("player is a player's name.")
        answer = self.ui(lambda: self.w.follow_for(pid, name))
        return answer or "Following.", None

    def t_unfollow_player(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        return self.ui(self.w.unfollow, pid) or "Stopped following.", None

    def t_follow_buffs(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        run = self.run_on(pid)
        bot = getattr(run, "bot", None) if run else None
        if not run or not getattr(run, "follows", None) or bot is None:
            raise ToolError("Game %d isn't following anyone (follow_player first)." % pid)
        bot.follow_buffs = bool(args.get("on"))
        return ("Buffs on." if bot.follow_buffs else "Buffs off."), None

    def follower(self, pid: int) -> Any:
        run = self.run_on(pid)
        bot = getattr(run, "bot", None) if run else None
        if not run or not getattr(run, "follows", None) or bot is None:
            raise ToolError("Game %d isn't following anyone (follow_player first)." % pid)
        return bot

    def t_follow_respawn(self, args: dict[str, Any]) -> Result:
        """As a trusted player's `respawn` message (messages.cmd_respawn)."""
        pid = self.pid(args)
        bot = self.follower(pid)
        how = str(args["method"])
        if how not in control.RESPAWNS:
            raise ToolError("method is crystal, map, city or ask.")
        if how == "ask":
            bot.follow_respawn = None
            return "It asks the leader after each death.", None
        if getattr(bot, "respawn_asked", False):
            bot.respawn_answer = how
            return "Answered the respawn question: %s." % how, None
        bot.follow_respawn = how
        return "After a death it respawns: %s." % how, None

    def t_return_home(self, args: dict[str, Any]) -> Result:
        """As a trusted player's `home` message (messages.cmd_home): the farm's own start, the last
        farm's start for an idle game, else the hearthstone."""
        from ..engine.bot import Stopped
        pid = self.pid(args)
        run = self.run_on(pid)
        bot = getattr(run, "bot", None) if run else None
        if run is not None and bot is not None:
            place = getattr(bot, "start_place", None) if not getattr(run, "walk", False) else None

            def back(b: Any) -> None:
                if place:
                    b.end_place = ("place", place[0], [place[1], place[2]])
                    done = Stopped("going back to where farming started, as the AI assistant asked")
                elif b.go_home(tries=2):          # stone: asked
                    done = Stopped("went home as the AI assistant asked")
                else:
                    b.log("The hearthstone didn't work.", speak=True)
                    return
                done.asked = True          # asked for: not the end of farming (no closing the game)
                raise done
            bot.requests.put(back)
            return ("Going back to where farming started." if place else "Going home with the hearthstone, "
                    "at the run's next safe moment."), {"pid": pid}
        place = self.ui(self.w.farm_start_for, pid)
        if place:
            self.errand(pid, "go %d at %d,%d\n" % (place[0], place[1], place[2]),
                        "going back to where farming started", walk=True)
            return "Walking back to where the last farm started.", {"pid": pid}
        self.errand(pid, "hearthstone\n", "going home", walk=True)
        return "Going home with the hearthstone.", {"pid": pid}

    def t_list_schedule_actions(self, args: dict[str, Any]) -> Result:
        items = self.ui(self.w.scheduled_items)
        rows = [{"type": kind, "name": name} for kind, name in items]
        return "%d things a schedule can run." % len(rows), rows

    def t_get_shortcuts(self, args: dict[str, Any]) -> Result:
        from .. import shortcuts
        table: shortcuts.Table = self.ui(lambda: dict(self.w.shortcut_table))
        rows = [{"action": a.id, "label": shortcuts.label(a), "keys": table[a.id].keys or "",
                 "where": table[a.id].where} for a in shortcuts.ACTIONS]
        return "%d actions, %d with keys." % (len(rows), sum(1 for r in rows if r["keys"])), rows

    def t_set_shortcut(self, args: dict[str, Any]) -> Result:
        """As File, Keyboard shortcuts: checked keys, no two actions on one, saved, in use at once."""
        from .. import shortcuts
        action = str(args["action"])
        if action not in shortcuts.BY_ID:
            raise ToolError("No action %s (get_shortcuts lists them)." % action)
        try:
            keys = shortcuts.canonical(str(args["keys"])) if str(args["keys"]).strip() else ""
        except shortcuts.BadKeys as e:
            raise ToolError(str(e)) from e
        if keys in shortcuts.RESERVED:
            raise ToolError("%s belongs to Windows' own editing keys." % keys)

        def change() -> str:
            table = {k: shortcuts.Shortcut(v.keys, v.where) for k, v in self.w.shortcut_table.items()}
            where = str(args.get("where") or table[action].where)
            if keys and where == shortcuts.EVERYWHERE:
                try:
                    shortcuts.hotkey(keys)
                except shortcuts.BadKeys as e:
                    raise ToolError(str(e)) from e
            table[action] = shortcuts.Shortcut(keys, where)
            clash = [pair for pair in shortcuts.clashes(table) if action in pair]
            if clash:
                other = clash[0][0] if clash[0][1] == action else clash[0][1]
                raise ToolError("%s is already %s's." % (keys, shortcuts.label(shortcuts.BY_ID[other])))
            try:
                shortcuts.save(table)
            except OSError as e:
                raise ToolError("Couldn't save the shortcuts: %s" % e) from e
            self.w.apply_shortcuts(table)
            return where
        where = self.ui(change)
        return "%s: %s (%s)." % (shortcuts.label(shortcuts.BY_ID[action]), keys or "no keys", where), None

    def keyboard_target(self, args: dict[str, Any]) -> tuple[str, dict[str, Any], str, str, str]:
        from ..engine import keyboard
        key = self.character(args)
        p = settings.load_profile(key)
        scope = str(args.get("scope") or "character")
        try:
            name = keyboard.profile_name(str(args["name"]))
        except ValueError as e:
            raise ToolError(str(e)) from e
        cls = keyboard.class_of(p)
        if scope == "class" and not cls:
            raise ToolError("The bot doesn't know this character's class yet: scan it first.")
        return key, p, scope, name, cls

    def t_save_keyboard_profile(self, args: dict[str, Any]) -> Result:
        from ..engine import keyboard
        key, _p, scope, name, cls = self.keyboard_target(args)
        try:
            layout = keyboard.Profile.model_validate(args["profile"]).model_dump(mode="json")
            keyboard.store(key, scope, name, layout, cls)
        except (ValidationError, ValueError) as e:
            raise ToolError("Not saved: %s" % e) from e
        self.ui(self.w.restore_lost)        # made again: what its deletion had disabled is on again
        return "Saved keyboard profile %s (%s)." % (name, scope), None

    def t_delete_keyboard_profile(self, args: dict[str, Any]) -> Result:
        from ..engine import keyboard
        key, p, scope, name, cls = self.keyboard_target(args)
        if not keyboard.saved_in(p, scope, name, cls):
            raise ToolError("No keyboard profile %s is saved for %s." % (name, scope))
        named = self.ui(lambda: self.w.lost_found(uses.KEYBOARD, name, character=key, scope=scope, cls=cls))
        keyboard.store(key, scope, name, None, cls)
        disabled = self.ui(self.w.lost_disable, uses.KEYBOARD, name, named)
        return disabled or "Deleted keyboard profile %s (%s)." % (name, scope), None

    def t_team(self, args: dict[str, Any]) -> Result:
        from ..engine import team
        pid = self.pid(args)
        action = str(args.get("action") or "")
        player = str(args.get("player") or "").strip()
        if action in ("accept", "leader") and not player:
            raise ToolError("%s needs the player's name." % action)
        jobs: dict[str, Callable[[Any], Any]] = {
            "accept": lambda bot: team.accept_application(bot, player),
            "leader": lambda bot: team.make_leader(bot, player, member_id=args.get("member_id")),
            "leave": lambda bot: team.leave(bot)}
        if action not in jobs:
            raise ToolError("action is accept, leader or leave.")
        run = self.run_on(pid)
        if run is not None and run.bot is not None:
            done: list[Any] = []
            finished = threading.Event()

            def job(bot: Any) -> None:
                try:
                    done.append(jobs[action](bot))
                finally:
                    finished.set()
            run.bot.requests.put(job)       # the run does it between two of its steps
            if not finished.wait(60):
                return "Asked the run to do it; it hasn't got to it within a minute.", None
            ok, text = done[0] if done else (False, "no answer")
        else:
            m = self.ui(lambda: self.w.messengers.get(pid))
            bot = m.idle_bot() if m is not None else None
            if bot is None:
                raise ToolError("Game %d isn't logged in, or its messages aren't ready yet." % pid)
            ok, text = jobs[action](bot)
        text = text if isinstance(text, str) else "; ".join(map(str, text))
        if not ok:
            raise ToolError(text)
        return text, None

    def t_voice_message(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        f = self.feed(pid)
        why = f.voice_ready()
        if why:
            raise ToolError(why)
        action = str(args.get("action") or "")
        if action == "play":
            why = f.play_voice(str(args.get("voice") or ""))
        elif action == "record":
            why = f.record_voice()
        elif action == "cancel":
            f.cancel_voice()
        elif action == "send":
            if args.get("confirm") is not True:
                raise ToolError("Sending a voice message needs confirm=true. Ask the player first.")
            if args.get("to"):
                to = f.id_of(str(args["to"]))
                if not to:
                    raise ToolError("%s's id isn't known yet: give their id." % args["to"])
                why = f.send_voice(to=to)
            else:
                key = {"team": "4", "gang": "3"}.get(str(args.get("channel") or "").lower())
                if key is None:
                    raise ToolError("Send to channel team or gang, or to a player.")
                why = f.send_voice(channel=key)
        else:
            raise ToolError("action is play, record, send or cancel.")
        if why:
            raise ToolError(why)
        return {"play": "Playing.", "record": "Recording.", "cancel": "Cancelled.",
                "send": "Sent in %d part(s)." % max(1, f.voice_parts)}[action], None

    def t_scan_character(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        self.need_idle(pid)
        name = self.ui(self.w.character, pid)
        if not name:
            raise ToolError("No character is logged in on game %d." % pid)

        def scan() -> None:
            self.w.scanned = getattr(self.w, "scanned", {})
            self.w.scanned.pop(name, None)
            self.w.auto_scan(name, pid)
        self.ui(scan)
        return "Scanned %s." % settings.profile_display(name), None

    def t_wait_for_run(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        start = self.w.event_seq
        end = time.monotonic() + max(1, min(control.LONGEST_WAIT, int(args.get("timeout") or 60)))
        while self.run_on(pid) is not None and time.monotonic() < end:
            time.sleep(0.5)
        ended = self.run_on(pid) is None
        rows = self.events(start, pid)[-30:]
        return ("The run ended." if ended else "Still running."), {"ended": ended, "lines": rows}

    def refresh_items(self, select: tuple[str, str] | None = None) -> None:
        self.ui(self.w.fill_runs, select)

    def t_save_plan(self, args: dict[str, Any]) -> Result:
        p = args.get("plan")
        if not jsonio.is_object(p) or not isinstance(p.get("name"), str) or not p["name"].strip():
            raise ToolError("plan is an object with a name (read_plan shows the format).")
        existing = next((n for n in plans.names() if n.casefold() == p["name"].strip().casefold()), None)
        if existing and not args.get("replace"):
            raise ToolError("A plan called %s exists: replace=true replaces it." % existing)
        try:
            p = plans.upgrade(dict(p, name=existing or p["name"].strip()))
            problem = script.check(plans.to_script(p))
            if problem:
                raise ToolError(problem)
            plans.save(p)
        except (ValidationError, ValueError, KeyError, TypeError) as e:
            raise ToolError("The plan isn't valid: %s" % e) from e
        self.refresh_items(("plan", p["name"]))
        return "Saved plan %s." % p["name"], None

    def t_save_script(self, args: dict[str, Any]) -> Result:
        name = str(args.get("name") or "").strip()
        text = str(args.get("text") or "")
        if not name or paths.safe_name(name) != name:
            raise ToolError("A script's name can't be empty or hold characters a file name can't.")
        existing = next((n for n in plans.script_names() if n.casefold() == name.casefold()), None)
        if existing and not args.get("replace"):
            raise ToolError("A script called %s exists: replace=true replaces it." % existing)
        problem = script.check(text)
        if problem:
            raise ToolError(problem)
        jsonio.save_text(plans.script_path(existing or name), text if text.endswith("\n") else text + "\n")
        self.refresh_items(("script", existing or name))
        return "Saved script %s." % (existing or name), None

    def t_delete_plan(self, args: dict[str, Any]) -> Result:
        kind, name = self.item(str(args["name"]), str(args.get("type")))
        named = self.ui(self.w.lost_found, kind, name)      # what names it: disabled after it is gone
        if kind == "plan":
            plans.delete(name)
        else:
            from .. import filelock
            filelock.delete(plans.script_path(name))
        disabled = self.ui(self.w.lost_disable, kind, name, named)
        self.refresh_items()
        return disabled or "Deleted %s %s." % (kind, name), None

    # ------------------------------------------------------------ Run, Disabled items
    @staticmethod
    def disabled_id(entry: lost.Entry) -> str:
        return "|".join((entry.where, entry.owner, entry.stage, entry.lost))

    def disabled_entries(self) -> list[lost.Entry]:
        return self.ui(lambda: list(lost.entries(self.w.lost_scheduler(), self.w.now())))

    def t_disabled_items(self, args: dict[str, Any]) -> Result:
        rows = [{"id": self.disabled_id(e), "disabled": e.group == 1, "text": e.line, "named": e.lost,
                 "can_enable": e.group == 1 and e.back and not e.blocked, "can_keep": lost.can_keep(e),
                 "choices": lost.choices(e)} for e in self.disabled_entries()]
        return "%d disabled, %d still on that name something missing." % (
            sum(1 for r in rows if r["disabled"]), sum(1 for r in rows if not r["disabled"])), rows

    def t_repair_disabled_item(self, args: dict[str, Any]) -> Result:
        entry = next((e for e in self.disabled_entries() if self.disabled_id(e) == str(args["id"])), None)
        if entry is None:
            raise ToolError("No disabled item has that id any more (disabled_items lists them).")
        action, new = str(args["action"]), str(args.get("item") or "")
        if action == "enable" and not (entry.group == 1 and entry.back and not entry.blocked):
            raise ToolError("It can't be enabled again: what it named isn't there, or its day has passed. Choose "
                            "another item for it.")
        if action == "keep" and not lost.can_keep(entry):
            raise ToolError("It has no switch of its own, so it can't be kept disabled.")
        if action == "choose" and new not in lost.choices(entry):
            raise ToolError("item is one of its choices (disabled_items lists them).")

        def repair() -> lost.Back:
            chosen, scheduler, now = [entry], self.w.lost_scheduler(), self.w.now()
            if action == "enable":
                return lost.turn_on(chosen, scheduler, now)
            if action == "keep":
                return lost.keep_off(chosen, scheduler, now)
            return lost.repoint(chosen, new, scheduler, now)
        back = self.ui(repair)
        for line in back.lines:
            applog.write(line)
        self.ui(self.w.refresh_chain_rows)
        self.refresh_items()
        if back.failed:
            raise ToolError(" ".join(back.failed))
        if self.disabled_id(entry) in {self.disabled_id(e) for e in self.disabled_entries()}:
            raise ToolError("Nothing changed: it is still in the list.")
        return {"enable": "Enabled again.", "keep": "It stays disabled.",
                "choose": "It now uses %s and is on." % new}[action], None

    def t_export_plan(self, args: dict[str, Any]) -> Result:
        name = self.item(str(args["name"]), "plan")[1]
        try:
            plans.export(name, str(args["path"]))
        except (OSError, ValueError) as e:
            raise ToolError("Couldn't export it: %s" % e) from e
        return "Exported %s to %s." % (name, args["path"]), None

    def t_import_plan(self, args: dict[str, Any]) -> Result:
        try:
            p = plans.read_import(str(args["path"]))
        except (OSError, ValueError) as e:
            raise ToolError("Couldn't import it: %s" % e) from e
        existing = next((n for n in plans.names() if n.casefold() == p["name"].casefold()), None)
        if existing and not args.get("replace"):
            raise ToolError("A plan called %s exists: replace=true replaces it." % existing)
        p["name"] = existing or p["name"]
        plans.save(p)
        self.refresh_items(("plan", p["name"]))
        return "Imported plan %s." % p["name"], None

    def t_set_character_settings(self, args: dict[str, Any]) -> Result:
        values = args.get("values")
        if not jsonio.is_object(values) or not values:
            raise ToolError("values maps setting names to new values.")
        banned = [k for k in values if k in CHARACTER_OFF_LIMITS]
        if banned:
            raise ToolError("Only the player changes %s (the game account), by logging in." % ", ".join(banned))
        key = self.character(args)
        current = settings.load_profile(key)
        unknown = [k for k in values if k not in settings.PROFILE_DEFAULTS and k not in current]
        if unknown:
            raise ToolError("No such character settings: %s (get_character_settings with schema=true lists them)."
                            % ", ".join(unknown))
        merged = {**current, **values}
        try:
            settings.Profile.model_validate(merged)
        except ValidationError as e:
            raise ToolError("Not saved: %s" % e) from e
        settings.save_profile(key, merged)
        more = ""
        if any(str(k).startswith("autopilot_") for k in values):
            more = self.sync_autopilot(key, merged)
        return "Saved %d settings of %s. A run going reads them when it next starts.%s" % (
            len(values), settings.profile_display(key), more), None

    def sync_autopilot(self, key: str, p: dict[str, Any]) -> str:
        """The Autopilot's daily schedule kept in step with its choices, as its window's Save does
        (upstream's set_autopilot did the same)."""
        from ..engine import autopilot
        from . import autopilot as window
        from .mainparts.base import saved_item
        display = settings.profile_display(key)
        chosen = str(autopilot.choices(p)["plan"] or "")
        try:
            item = autopilot.item_for(p, display, window.plan_text(saved_item(chosen) if chosen else None))
        except OSError as e:
            return " The daily start couldn't be set: %s." % e

        def sync() -> str:
            sid = window.sync_schedule(self.w.scheduler, p, key, item, self.w.now())
            self.w.fill_runs()          # a script of the day it wrote shows in the Plans tab
            return sid
        try:
            sid = self.ui(sync)
        except ValueError as e:
            return " The daily start couldn't be set: %s." % e
        if sid != str(p.get("autopilot_schedule") or ""):
            p["autopilot_schedule"] = sid
            settings.save_profile(key, p)
        return " Daily start: %s." % ("schedule %s" % sid if sid else "none")

    def t_set_app_settings(self, args: dict[str, Any]) -> Result:
        values = args.get("values")
        if not jsonio.is_object(values) or not values:
            raise ToolError("values maps setting names to new values.")
        banned = [k for k in values if k in APP_OFF_LIMITS]
        if banned:
            raise ToolError("Only the player can change %s, in Uncle Farmer's Settings." % ", ".join(banned))

        def apply() -> str:
            unknown = [k for k in values if k not in settings.APP_DEFAULTS and k not in self.w.s]
            if unknown:
                raise ToolError("No such settings: %s." % ", ".join(unknown))
            merged = {**self.w.s, **values}
            try:
                settings.AppSettings.model_validate(merged)
            except ValidationError as e:
                raise ToolError("Not saved: %s" % e) from e
            old_lang = self.w.s.get("language")
            self.w.s.update(values)
            settings.save_app(self.w.s)
            return " Restart Uncle Farmer for the new language." if self.w.s.get("language") != old_lang else ""
        more = self.ui(apply)
        return "Saved %d settings.%s" % (len(values), more), None

    def t_export_character_settings(self, args: dict[str, Any]) -> Result:
        key = self.character(args)
        try:
            settings.export_profile(key, str(args["path"]))
        except (OSError, ValueError) as e:
            raise ToolError("Couldn't export them: %s" % e) from e
        return "Exported %s's settings to %s." % (settings.profile_display(key), args["path"]), None

    def t_copy_character_settings(self, args: dict[str, Any]) -> Result:
        from .. import copysettings
        key = self.character(args)
        source = self.character({"character": args.get("from")}) if args.get("from") else ""
        if not source or source == key:
            raise ToolError("from names another character with settings (list_characters).")
        parts = args.get("parts")
        if not jsonio.is_array(parts) or not parts:
            raise ToolError("parts lists what to copy: %s." % ", ".join(control.COPY_PARTS))
        try:
            merged, lines = copysettings.copy_parts(settings.load_profile(key), settings.load_profile(source),
                                                    [str(p) for p in parts], bool(args.get("replace")))
            settings.Profile.model_validate(merged)
        except (ValueError, ValidationError) as e:
            raise ToolError("Not saved: %s" % e) from e
        settings.save_profile(key, merged)
        text = "Copied from %s to %s. %s. A run going reads them when it next starts." % (
            settings.profile_display(source), settings.profile_display(key), "; ".join(lines))
        return text, lines

    def t_import_character_settings(self, args: dict[str, Any]) -> Result:
        key = self.character(args)
        try:
            _source, imported = settings.read_profile_export(str(args["path"]))
            settings.import_profile(key, imported)
        except (OSError, ValueError) as e:
            raise ToolError("Couldn't import them: %s" % e) from e
        return "Imported the settings into %s. Scan it before farming if its skills or keys changed." % (
            settings.profile_display(key)), None

    def schedule_fields(self, raw: dict[str, Any], base: dict[str, Any] | None = None) -> dict[str, Any]:
        out = dict(base or {})
        if raw.get("character"):
            out["character"] = settings.profile_name(self.character({"character": raw["character"]}))
        if raw.get("name"):
            out["item"] = "%s:%s" % self.item(str(raw["name"]), raw.get("type") if raw.get("type") in
                                                ("plan", "script", "tool", "trigger") else None)
        for k in ("repeat", "time", "date", "days", "enabled"):
            if k in raw:
                out[k] = raw[k]
        out.setdefault("enabled", True)
        return out

    def t_add_schedule(self, args: dict[str, Any]) -> Result:
        fields = self.schedule_fields(args)

        def add() -> dict[str, Any]:
            return self.w.scheduler.add(fields, self.w.now())
        try:
            s = self.ui(add)
        except ValueError as e:
            raise ToolError(str(e)) from e
        return "Added schedule %s: %s." % (s["id"], schedule.describe_when(s)), s

    def t_update_schedule(self, args: dict[str, Any]) -> Result:
        sid = str(args["id"])
        given = args.get("fields")
        raw: dict[str, Any] = given if jsonio.is_object(given) else {}
        s0 = self.ui(self.w.scheduler.get, sid)
        if s0 is None:
            raise ToolError("No schedule has id %s." % sid)
        fields = self.schedule_fields(raw, {k: v for k, v in s0.items() if k not in ("id", "history", "handled")})
        try:
            s = self.ui(lambda: self.w.scheduler.update(sid, fields, self.w.now()))
        except ValueError as e:
            raise ToolError(str(e)) from e
        return "Changed schedule %s." % sid, s

    def t_set_schedule_enabled(self, args: dict[str, Any]) -> Result:
        sid = str(args["id"])
        if self.ui(self.w.scheduler.get, sid) is None:
            raise ToolError("No schedule has id %s." % sid)
        self.ui(lambda: self.w.scheduler.set_enabled(sid, bool(args["enabled"]), self.w.now()))
        return "Schedule %s is %s." % (sid, "on" if args["enabled"] else "off"), None

    def t_delete_schedule(self, args: dict[str, Any]) -> Result:
        sid = str(args["id"])
        if self.ui(self.w.scheduler.get, sid) is None:
            raise ToolError("No schedule has id %s." % sid)
        self.ui(self.w.scheduler.remove, sid)
        return "Deleted schedule %s." % sid, None

    def t_send_chat(self, args: dict[str, Any]) -> Result:
        channel = str(args.get("channel") or "").lower()
        room = str(args.get("room") or "").strip()
        if room:
            if not chat.is_room(room) or chat.room_of(room)[0] not in chat.ROOM_CHANNELS or not chat.room_of(room)[1]:
                raise ToolError("room is a key from chat_rooms, such as 5@10.")
            key = room
        elif channel in CHANNEL_NUMBERS:
            key = str(CHANNEL_NUMBERS[channel])
        else:
            raise ToolError("channel is one of: %s (or give a room)" % ", ".join(CHANNEL_NUMBERS))
        text = self.chat_text(args)
        if args.get("reply_to"):
            from .. import chat_filters
            text = chat_filters.reply_text(str(args["reply_to"]), text)
        why = self.feed(self.pid(args)).say_to(key, text)
        if why:
            raise ToolError(why)
        return "Sent.", None

    @staticmethod
    def chat_text(args: dict[str, Any]) -> str:
        """A line to send, as upstream's MCP checked it: one line, no NUL, at most the game's length."""
        text = str(args["text"])
        if "\x00" in text or "\n" in text or "\r" in text:
            raise ToolError("text is one line, without control characters.")
        if len(text) > script.CHAT_MOST:
            raise ToolError("text is at most %d characters (this is %d)." % (script.CHAT_MOST, len(text)))
        return text

    def t_send_private_message(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        self.chat_text(args)
        f = self.feed(pid)
        who = str(args["to"]).strip()
        to = f.id_of(who)
        if not to:
            raise ToolError("The game hasn't shown %s yet, so their id isn't known: give their id instead." % who)
        m = self.ui(lambda: self.w.messengers.get(pid))
        if m is None or not m.ready:
            raise ToolError("Private messages aren't ready in this game yet.")
        m.send(to, who, str(args["text"]), first=True)
        return "Sent to %s." % who, None

    def t_get_chat_filters(self, args: dict[str, Any]) -> Result:
        from .. import chat_filters
        rules = chat_filters.dump(chat_filters.load(self.ui(lambda: dict(self.w.s))))
        return "%d chat filters, %d on." % (len(rules), sum(1 for r in rules if r["enabled"])), rules

    def t_set_chat_filters(self, args: dict[str, Any]) -> Result:
        from .. import chat_filters
        raw = args.get("rules")
        if not jsonio.is_array(raw):
            raise ToolError("rules is a list.")
        rules: list[chat_filters.Filter] = []
        for row in raw:
            if not jsonio.is_object(row):
                raise ToolError("Each rule is an object.")
            rid = row.get("id")
            try:
                rule = chat_filters.make_filter(str(row.get("mode") or ""), str(row.get("text") or ""),
                                                bool(row.get("enabled", True)), bool(row.get("case_sensitive", True)),
                                                rid if isinstance(rid, str) else None)
                rules = chat_filters.add(rules, rule)
            except ValueError as e:
                raise ToolError("%s: %s" % (row.get("text"), e)) from e
        dumped = chat_filters.dump(rules)

        def save() -> None:
            self.w.s["chat_filters"] = dumped
            settings.save_app(self.w.s)
        self.ui(save)
        return "Saved %d chat filters." % len(rules), dumped

    def t_get_triggers(self, args: dict[str, Any]) -> Result:
        from ..engine import triggers
        key = self.character(args)
        p = settings.load_profile(key)
        try:
            data = {stage: triggers.sequence(p, stage)["steps"] for stage in triggers.STAGES}
        except ValueError as e:
            raise ToolError(str(e)) from e
        text = "; ".join("%s: %s" % (stage, ", ".join(s["action"] for s in rows if s["enabled"]) or "nothing")
                         for stage, rows in data.items())
        return text, data

    def t_set_triggers(self, args: dict[str, Any]) -> Result:
        from ..engine import triggers
        key = self.character(args)
        stage = str(args.get("stage") or "")
        raw = args.get("steps")
        if stage not in triggers.STAGES or not jsonio.is_array(raw):
            raise ToolError("stage is before or after, and steps a list.")
        rows: list[dict[str, Any]] = []
        for row in raw:
            if not jsonio.is_object(row) or not isinstance(row.get("action"), str):
                raise ToolError("Each step has an action.")
            action: str = row["action"]
            if action.startswith("script:"):
                self.item(action[7:].strip(), "script")
            try:
                rows.append(triggers.step(action, row.get("delay", 0), row.get("enabled", True),
                                          row.get("deterministic", False)))
            except ValueError as e:
                raise ToolError("%s: %s" % (action, e)) from e
        p = settings.load_profile(key)
        old = p.get("trigger_sequences")
        seqs: dict[str, Any] = dict(old) if jsonio.is_object(old) else {}
        other = "after" if stage == "before" else "before"
        if other not in seqs:                 # the other list keeps what it had, old ticks included
            try:
                seqs[other] = triggers.sequence(p, other)
            except ValueError:
                pass
        seqs[stage] = {"steps": rows}
        p["trigger_sequences"] = seqs
        settings.save_profile(key, p)
        return "Saved the %s farming list of %s: %d steps." % (stage, settings.profile_display(key), len(rows)), rows

    def t_set_messages_settings(self, args: dict[str, Any]) -> Result:
        values: dict[str, Any] = dict(args.get("values") or {}) if jsonio.is_object(args.get("values")) else {}
        bad = [k for k in values if k not in messages.DEFAULTS]
        if bad:
            raise ToolError("Not private-message settings: %s." % ", ".join(bad))
        wrong = [k for k, v in values.items() if not self.pm_value_fits(k, v)]
        if wrong:
            raise ToolError("Wrong value for %s (get_messages_settings shows each one's kind)." % ", ".join(wrong))
        if jsonio.is_array(args.get("trusted")):
            values["pm_trusted"] = [str(x).strip() for x in args["trusted"] if str(x).strip()]
        if values:
            def apply() -> None:            # the pm_ settings live in settings.json beside the others
                self.w.s.update(values)
                settings.save_app(self.w.s)
            self.ui(apply)
        for key, path in (("replies", messages.REPLIES_FILE), ("goodbyes", messages.GOODBYES_FILE)):
            if jsonio.is_array(args.get(key)):
                messages.save_lines(path, [str(x) for x in args[key]])
        return "Saved.", None

    @staticmethod
    def pm_value_fits(key: str, value: Any) -> bool:
        """A pm_ setting's new value is of its default's kind, one of its choices, and never below 0
        (upstream's MCP checked them as strictly): a wrong one would change who may command the bot."""
        default = messages.DEFAULTS[key]
        if key in PM_CHOICES:
            return value in PM_CHOICES[key]
        if isinstance(default, bool):
            return isinstance(value, bool)
        if isinstance(default, int):
            return isinstance(value, int) and not isinstance(value, bool) and value >= 0
        if key == "pm_delay":
            return (jsonio.is_array(value) and len(value) == 2
                    and all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in value)
                    and value[0] <= value[1])
        if key == "pm_trusted":
            return jsonio.is_array(value) and all(isinstance(x, str) and x.strip() for x in value)
        return isinstance(value, type(default))

    def t_forget_answered(self, args: dict[str, Any]) -> Result:
        self.ui(self.w.forget_answered)
        return "Everyone can get replies again.", None

    def t_set_game_speech(self, args: dict[str, Any]) -> Result:
        talk = bool(args.get("talk"))
        if args.get("every"):
            self.ui(self.w.set_game_speech, talk, True)
            return ("Every game talks." if talk else "Every game is muted."), None
        pid = self.pid(args)
        try:
            with AgentLink(pid=pid, timeout=3) as a:
                now = a.send("speech " + ("on" if talk else "off"))
        except (AgentError, OSError) as e:
            raise ToolError("The game didn't answer: %s" % e) from e
        return "Game %d's speech is %s." % (pid, now), None

    def t_speak_results(self, args: dict[str, Any]) -> Result:
        name = settings.profile_name(self.character(args))
        text, _data = self.t_results({**args, "period": "run"})
        line = text.splitlines()[0] if text else name
        self.ui(speech.speak, line)
        return "Spoke: %s" % line, None

    def t_set_sound_silencer(self, args: dict[str, Any]) -> Result:
        try:
            rows = silencer.validate(args.get("rows"))
        except ValueError as e:
            raise ToolError(str(e)) from e
        app = settings.load_app()
        app[silencer.KEY] = rows
        settings.save_app(app)
        self.ui(lambda: self.w.s.__setitem__(silencer.KEY, rows))
        applied, failed = 0, 0
        for pid, _n, _w in self.games():
            try:
                with AgentLink(pid=pid, timeout=5) as a:
                    silencer.apply_saved(a)
                    applied += 1
            except (AgentError, OSError, ValueError):
                failed += 1
        return "Saved %d sounds; muting applied in %d games%s." % (
            len(rows), applied, ", not confirmed in %d" % failed if failed else ""), None

    def t_open_game_window(self, args: dict[str, Any]) -> Result:
        folder = self.w.s.get("game_folder", "")
        if not gameinstall.is_game_folder(folder) or gameinstall.status(folder) != "installed":
            raise ToolError("The agent isn't installed in the game yet (install_agent).")
        import subprocess
        subprocess.Popen([os.path.join(folder, "mw.exe")], cwd=folder, close_fds=True,
                         creationflags=getattr(subprocess, "DETACHED_PROCESS", 0x8))
        self.ui(lambda: wx.CallLater(8000, self.w.refresh_games))
        return "Opening another game window. The player logs in; list_games(refresh=true) sees it.", None

    def t_close_game(self, args: dict[str, Any]) -> Result:
        pid = self.pid(args)
        if args.get("force"):               # a game that no longer answers: its program is ended, its run after it
            left = gameinstall.close_games([pid], force=True)
            self.ui(self.w.refresh_games)
            return ("Game %d was closed by force." % pid) if not left else "Game %d didn't close." % pid, None
        if self.run_on(pid) is not None:
            self.ui(self.w.stop, pid)
            end = time.monotonic() + 60
            while self.run_on(pid) is not None and time.monotonic() < end:
                time.sleep(0.5)
        left = gameinstall.close_games([pid])
        return ("Game %d is closed." % pid) if not left else "Game %d didn't close." % pid, None

    def t_install_agent(self, args: dict[str, Any]) -> Result:
        folder = str(args.get("folder") or self.w.s.get("game_folder", ""))
        if not gameinstall.is_game_folder(folder):
            raise ToolError("%s isn't a Mist World folder (the one with mw.exe)." % (folder or "No folder"))
        if self.ui(lambda: bool(self.w.runs)):
            raise ToolError("Stop every running bot first.")
        games = agentfix.running_pids()
        left = gameinstall.close_games(games) if games else []
        if left:
            raise ToolError("Mist World windows that didn't close: %d." % len(left))
        try:
            gameinstall.install(folder)
        except OSError as e:
            raise ToolError("Couldn't change the game's settings: %s" % e) from e

        def remember() -> None:
            if self.w.s.get("game_folder") != folder:
                self.w.s["game_folder"] = folder
                settings.save_app(self.w.s)
        self.ui(remember)
        return "The agent is installed. Start Mist World again: it loads the agent as it starts.", None

    def t_remove_agent(self, args: dict[str, Any]) -> Result:
        folder = str(args.get("folder") or self.w.s.get("game_folder", ""))
        if not gameinstall.is_game_folder(folder):
            raise ToolError("%s isn't a Mist World folder." % (folder or "No folder"))
        try:
            gameinstall.uninstall(folder)
        except OSError as e:
            raise ToolError("Couldn't change the game's settings: %s" % e) from e
        return "The agent is removed from the game's settings.", None

    def t_install_update(self, args: dict[str, Any]) -> Result:
        if not updater.frozen():
            raise ToolError("This copy runs from source: it updates with git pull.")
        if self.ui(lambda: bool(self.w.runs)):
            raise ToolError("Stop every running bot first.")
        try:
            rel = updater.latest(update_channel=updater.channel(self.w.s.get("update_channel")))
        except updater.UpdateError as e:
            raise ToolError("Couldn't reach GitHub: %s" % e) from e
        if rel is None or not updater.is_newer(rel["version"], updater.installed_version()):
            return "There is no newer version.", None
        games = agentfix.running_pids()
        if games and gameinstall.close_games(games):
            raise ToolError("Some Mist World windows didn't close.")
        self.ui(self.w._download_update, rel)     # pyright: ignore[reportPrivateUsage]
        return "Downloading %s; Uncle Farmer closes and starts again as it." % rel["version"], None

    def t_clear_log(self, args: dict[str, Any]) -> Result:
        def clear() -> None:
            self.w.log_lines.clear()
            self.w.log_box.Clear()
        self.ui(clear)
        return "The log is empty.", None

    def t_quit(self, args: dict[str, Any]) -> Result:
        def close_when_stopped(tries: int = 0) -> None:
            if self.w.destroyed:
                return
            if self.w.runs and tries < 240:          # a run can take a while to end safely
                wx.CallLater(500, close_when_stopped, tries + 1)
                return
            self.w.close_reason = "another program asked (control)"
            if not self.w.runs:
                self.w.Close()

        def close() -> None:
            for run in list(self.w.runs.values()):
                run.stop()
            close_when_stopped()
        self.ui(close)
        return "Uncle Farmer is stopping its bots and closing.", None

    def t_agent_command(self, args: dict[str, Any]) -> Result:
        if not self.w.s.get("mcp_raw_agent"):
            raise ToolError("Raw agent commands are off. The player can allow them in Uncle Farmer: File, Settings, "
                            "Control, \"Also let them send raw commands to the game agent\".")
        pid = self.pid(args)
        line = str(args.get("command") or "").strip()
        if not line or "\n" in line:
            raise ToolError("command is one line.")
        if line.split()[0].lower() == "auth":
            raise ToolError("The connection is already authenticated.")
        try:
            with AgentLink(pid=pid, timeout=15) as a:
                if line.split()[0].lower() in ("key", "keydown", "type", "typeenter", "slot", "use", "select"):
                    a.send("arm")
                answer = a.send(line)
        except (AgentError, OSError) as e:
            raise ToolError("The game didn't answer: %s" % e) from e
        data: Any = answer
        try:
            data = jsonio.loads(answer)
        except (ValueError, AttributeError):
            pass
        return answer[:4000], data
