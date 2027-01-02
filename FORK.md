# What Mist Bot changes in Uncle Farmer

Mist Bot is a fork of [Uncle Farmer](https://github.com/afnannasir/uncle-farmer). Its `dev` branch
takes in Uncle Farmer's `dev` from time to time. This file lists what the fork changes, so a merge
keeps it, and says how each kind of conflict is settled.

## Merging from upstream

```
uv run python sync_upstream.py          what's new upstream, and which files would conflict
uv run python sync_upstream.py merge    merge, settle the usual conflicts, rebuild generated files
uv run pytest tests/test_fork.py        did the merge undo anything below?
uv run pytest tests/test_mcp.py         the MCP tools against the merged code
uv run python check.py                  everything else
```

**Every merge checks the MCP tools.** Upstream adds features without knowing about the fork's
control by other programs, so after each merge, before the release:

1. Read the "MCP check" line the report prints: upstream's new code files under `unclefarmer/gui/`
   and `unclefarmer/engine/`, the new windows and jobs.
2. For each new feature a player can start, stop or read (a Tools job, a Run menu command, a window
   with its own state), decide whether an assistant needs it, and add it: a job goes in
   `control.TOOL_NAMES` (and `CONFIRMED`/`CHECKABLE` in `gui/remote.py` when it spends or has a
   check); anything else becomes a tool in `control.TOOLS` with a `t_<name>` in `gui/remote.py`,
   and a test in `tests/test_mcp.py`. A feature that is only new settings needs nothing: the
   settings tools already read and change every character and app setting.
3. Check the tools still read what upstream changed: a file moved (results per character in
   1.0.14), a renamed window method (pyright finds those), or a new way a game can be busy (the
   character chain in 1.0.15, which `stop` must end).
4. Note the new tools in the changelog under "Control by an AI assistant".

`tests/test_mcp.py` fails by itself when a new job appears in `engine/triggers.TOOLS` without a
`run_tool` entry.

Upstream had an MCP server of its own for two days (its #318 and #323, 11 December 2026, taken out
again in #331): an HTTP server on port 8765 with a token, through the `mcp` package. The fork kept
its own (stdio, the named pipe, confirm=true for what spends or sends) and took over what upstream's
did better in 1.0.18: arguments checked against each tool's schema (`control.check_args`: no
unknown name, no "false" for a boolean), a call the window never got to is dropped instead of run
late, chat lines at most 300 characters on one line, `game_folder` and `login_email` left to the
player, the pm_ settings checked, `run_script` asking confirm for spending commands and starting only
for the character it was meant for, and the tools it had that the fork lacked: `follow_respawn`,
`return_home`, `list_schedule_actions`, `get_shortcuts`/`set_shortcut`, `save_keyboard_profile`/
`delete_keyboard_profile`, `character_chain` next and set, `team` leader by `member_id`, and the
Autopilot's daily schedule kept in step when its settings change. If upstream brings an MCP server
back, compare it the same way before merging.

`sync_upstream.py merge` commits nothing. It settles these by itself:

- **Version** (`pyproject.toml`, `unclefarmer/__init__.py`, `uv.lock`): the fork's own numbers.
  Upstream numbers its releases differently (1.1.0 while the fork was at 1.0.6).
- **Requirements**: exported again from the merged `uv.lock`.
- **Translations**: upstream's `.pot`, `.po` and `.mo`, then the fork's own Roman Urdu put back
  where upstream's file has none (Donate, the Control tab, the message title), then rebuilt.
  `sync_upstream.py translations` does this step again on its own. A language new from upstream
  has none of the fork's texts: translate them in its .po file.
- **The fork's updater** (`updater.py`, the update window, `release.py`, `build_exe.py` and their
  tests): the fork's, even where upstream's changes merged without a conflict. Upstream's own
  updater (`bootstrap.exe`, `update_recovery.py`, `update_compat.py`, its signed manifests, their tests
  and docs) is left out. `ci_build.py` and `.github/workflows/ci.yml` stay the fork's too: upstream's
  publish its signed builds. `startcheck.py` is upstream's, but reads `__compiled__.containing_dir`
  here, since the one exe unpacks itself to a temporary folder it must not take for its own. A call into
  upstream's updater elsewhere still has to be found by hand; pyright in `check.py` finds it.
- **README.md and CONTRIBUTING.md**: the fork's. Upstream has rewritten both in a style the fork
  doesn't use. New facts in upstream's version are carried over by hand.

Left for a person:

- **CHANGELOG.md**: upstream sometimes adds its new entries to a section the fork has already
  released. They go under `## Unreleased`, above the fork's newest version.
- **docs/USER_GUIDE.md**: the fork's plain guide stays; upstream's new facts are written into it.
- **Code**: see below. Most of the fork's code is in files upstream doesn't have, so code
  conflicts are rare and small.

Upstream's tags are never fetched: it has its own `v1.0.1`.

## The fork's changes

Each is held by a test in `tests/test_fork.py`.

| What | Where |
|---|---|
| Updates from this fork's releases, one signed exe (Ed25519, `MistBot-update-v1`) | `unclefarmer/updater.py`, `release.py` |
| Releases also carry `MistBot-<version>.zip`, the exe in a `Mist Bot` folder | `release.py` |
| One exe build (Nuitka onefile) | `build_exe.py`, `unclefarmer/paths.py` |
| Contact, Telegram updates channel, donations (Ernesto's) | `unclefarmer/contact.py`, `unclefarmer/gui/contact.py`, Help menu in `unclefarmer/gui/main.py` (`help_telegram` and `help_donate` in upstream's `unclefarmer/shortcuts.py`, Donate in `dialog_opens`) |
| Update check every 6 hours while open | `unclefarmer/gui/mainparts/updates.py`, `first_run` in `editing.py` |
| A message from Ernesto, shown once (`message.txt` beside the web page; `message_seen` in settings.json) | new file `unclefarmer/message.py`; `check_message` in `unclefarmer/gui/mainparts/updates.py` |
| Control by other programs (MCP) | new files `unclefarmer/control.py`, `unclefarmer/mcpserver.py`, `unclefarmer/gui/remote.py`; hooks listed below |
| Control by AI agents over the network (http, OAuth) | new files `unclefarmer/webserver.py`, `unclefarmer/webauth.py`, `tests/test_web_mcp.py`; `web_group` in `unclefarmer/gui/setup.py` |
| Web page | `site/mistbot/index.html` (www.kurnal.tech/mistbot/) |
| A gap between two casts of a Priest's Recover (`recover_every`) | new file `unclefarmer/engine/healgap.py`; hooks listed below |

The MCP feature touches upstream's files only at these points, each a few lines:

- `unclefarmer/__main__.py`: `--mcp` starts `mcpserver.main()`.
- `unclefarmer/settings.py`: `mcp_control`, `mcp_raw_agent`, `mcp_web`, `mcp_web_url` and `mcp_web_port` in `APP_DEFAULTS` and `AppSettings`.
- `unclefarmer/gui/main.py`: `self.events`, `self.event_lock`, `self.event_seq`, `self.remote`, and
  `remote.stop()` in `on_close`.
- `unclefarmer/gui/mainparts/logpane.py`: `_append` numbers each log line into `self.events`.
- `unclefarmer/gui/mainparts/runs.py`: `errand_on(pid, ...)`, which `run_errand` now calls.
- `unclefarmer/gui/mainparts/editing.py`: `first_run` starts `self.remote`; `open_setup` calls
  `refresh_web` when a network setting changed.
- `unclefarmer/gui/mainparts/lostitems.py`: `lost_disable`, `lost_after_delete` without its box.
- `unclefarmer/report.py`: `mask` hides the web address.
- `unclefarmer/gui/mainparts/base.py`: the declarations of the above.
- `unclefarmer/gui/setup.py`: the Control tab.

`copy_character_settings` keeps its logic in the fork's own `unclefarmer/copysettings.py`, built on
upstream's `engine/profilecopy.py` and `engine/bagcopy.py`.

The Recover gap touches upstream's files at these points:

- `unclefarmer/settings.py`: `recover_every` in `PROFILE_DEFAULTS` and `Profile`.
- `unclefarmer/engine/combat.py`: `SkillBook._cooldown` returns `healgap.cooldown(...)`.
- `unclefarmer/gui/profile.py`: the field on Advanced's Low HP page, and its save.

A new tool or setting that reaches files or programs of the computer, the microphone, or lets another
player command the bot also goes in `control.WEB_REFUSED` or `WEB_SETTINGS_REFUSED`.

A new tool goes in `control.TOOLS` with a `t_<name>` method in `gui/remote.py`. It calls the
window's or the engine's own functions, so upstream's changes to those reach it without a merge.
