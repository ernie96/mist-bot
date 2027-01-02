"""Bring Uncle Farmer's own dev branch (the `upstream` remote) into this fork's dev.

    uv run python sync_upstream.py            what's new upstream, and which files would conflict
    uv run python sync_upstream.py merge      merge it, settle the conflicts that always go the same way,
                                              rebuild the generated files, and say what is left
    uv run python sync_upstream.py translations
                                              rebuild the translations with the fork's own put back
                                              (merge does it when no code conflict is left)

Nothing is committed and nothing is pushed: look at what's left, finish it, run check.py, commit.
Upstream's tags are never fetched (it has its own v1.0.1, not this fork's).

The files settled here, and how (FORK.md says why):
  - the version (pyproject.toml, unclefarmer/__init__.py, uv.lock): this fork's numbers. Upstream's
    own changes to pyproject.toml (a dependency added or dropped) are printed, to be carried over
    by hand before uv.lock is made again with `uv lock`
  - lang/*.pot, lang/*.po, lang/*/LC_MESSAGES/*.mo: upstream's, then this fork's own translations
    put back where upstream's file has none, then rebuilt with `python -m unclefarmer --strings`
  - README.md and CONTRIBUTING.md: this fork's (upstream rewrites them in its own style; new facts
    are carried over by hand, which this says)
  - the fork's updater (FORK_OWNED): kept as the fork has it, conflicting or not; upstream's own
    updater files (FORK_DROPPED: bootstrap.exe, its recovery, their tests and docs) left out. Code
    elsewhere that calls upstream's updater still has to be found: check.py's pyright does that.
Everything else that conflicts is listed for a person to settle: CHANGELOG.md (upstream's new
entries go under "Unreleased", above this fork's released versions), docs/USER_GUIDE.md and code.
Then tests/test_fork.py says whether the merge undid anything this fork depends on.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REMOTE, BRANCH = "upstream", "dev"
OURS = ("pyproject.toml", "unclefarmer/__init__.py", "README.md", "CONTRIBUTING.md")
# The fork's own updater (one signed exe): these stay as the fork has them after every merge, even
# when they merged without a conflict (a clean merge can still pull in calls to upstream's updater).
FORK_OWNED = ("unclefarmer/updater.py", "unclefarmer/gui/mainparts/updates.py", "release.py", "build_exe.py",
              "tests/test_updater.py", "tests/test_update_channels.py", "tests/test_ci_build.py",
              "tests/test_built_copy.py", "tests/test_update_blocked.py", "ci_build.py", ".github/workflows/ci.yml")
# Upstream's own updater (bootstrap.exe and its recovery), which the fork leaves out.
FORK_DROPPED = re.compile(r"^(unclefarmer/update_recovery\.py|unclefarmer/native/bootstrap\.c|"
                          r"docs/UPDATER_[A-Z_]+\.md|tests/test_update(r)?_(recovery|hardening|reliability|compat|agent_running)\.py|"
                          r"update_compat\.py|tests/data/compat/.*|"
                          # its signed manifests (switched off upstream; the fork signs its one exe itself)
                          r"sign_release\.py|verify_release\.py|unclefarmer/(ed25519|update_keys|update_trust)\.py|"
                          r"tests/(test_ed25519|test_sign_release|test_update_signature|test_update_signed_download|"
                          r"test_release_checks|test_update_robustness|update_test_key|test_ci_signing|test_stable_signing|"
                          r"test_update_mandatory|test_dev_publishing|fake_github)\.py|"
                          r"tests/data/ed25519_rfc8032\.json|\.github/rulesets/stable-tags\.json)$")
REGENERATED = re.compile(r"^(lang/.*\.(pot|po|mo)|uv\.lock)$")


def git(*args: str, check: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        sys.exit("git %s failed:\n%s" % (" ".join(args), r.stderr.strip()))
    return r.stdout


def run(*cmd: str) -> None:
    print("$", " ".join(cmd))
    if subprocess.call(list(cmd), cwd=ROOT) != 0:
        sys.exit("that failed: fix it, then go on by hand")


def fetch() -> str:
    git("fetch", REMOTE, "--no-tags", "--prune")
    return "%s/%s" % (REMOTE, BRANCH)


def report(theirs: str) -> list[str]:
    new = git("log", "--no-merges", "--format=%h %cs %an: %s", "HEAD.." + theirs).strip()
    print("New on %s:\n%s\n" % (theirs, new or "(nothing)"))
    for b in git("branch", "-r", "--format=%(refname:short)").split():
        if b.startswith(REMOTE + "/") and not b.endswith("/HEAD") and b != theirs:
            ahead = git("rev-list", "--count", theirs + ".." + b).strip()
            if ahead != "0":
                print("%s has %s commit(s) not in %s yet" % (b, ahead, theirs))
    agent = re.findall(r"static final int VERSION = (\d+)", git("diff", "HEAD..." + theirs, "--", "agent/src"))
    if agent:
        print("Game agent version: %s" % " -> ".join(agent))
    trial = git("merge-tree", "--write-tree", "--name-only", "HEAD", theirs, check=False)
    conflicts = re.findall(r"CONFLICT \([^)]*\): Merge conflict in (.+)", trial)
    print("Would conflict: %s" % (", ".join(conflicts) or "nothing"))
    mcp_review(theirs)
    return conflicts


# Where upstream's new features show up for the MCP tools (control.TOOLS, gui/remote.py): a new
# window feature (gui/mainparts), a new job or engine part (engine), a new window (gui).
MCP_AREAS = ("unclefarmer/gui/", "unclefarmer/engine/")


def mcp_review(theirs: str) -> list[str]:
    """Upstream's new source files, for the MCP check every merge makes: does an assistant need a
    tool (or a run_tool job) for what they do? tests/test_mcp.py also fails on a new job."""
    added = [p for p in git("diff", "--name-only", "--diff-filter=A", "HEAD..." + theirs, "--").split("\n")
             if p.endswith(".py") and p.startswith(MCP_AREAS)]
    print("MCP check: new upstream code to review for tools: %s" % (", ".join(added) or "none"))
    return added


def conflicted() -> list[str]:
    return [p for p in git("diff", "--name-only", "--diff-filter=U").split("\n") if p]


def restore_translations(before: dict[str, str]) -> int:
    """Put this fork's own translations back where the merged .po has none (upstream's file lacks
    the fork's own texts, such as Donate)."""
    sys.path.insert(0, ROOT)
    from unclefarmer import catalog
    filled = 0
    for path, old_text in before.items():
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        _h, old_entries, _o = catalog._parse(old_text)  # pyright: ignore[reportPrivateUsage]
        old = {k: v for k, v in old_entries if v}
        with open(full, encoding="utf-8") as f:
            header, entries, obsolete = catalog._parse(f.read())  # pyright: ignore[reportPrivateUsage]
        out: list[tuple[str, str]] = []
        for k, v in entries:
            if not v and old.get(k):
                v, filled = old[k], filled + 1
            out.append((k, v))
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(catalog.render_po(header, out, obsolete))
    return filled


def head_catalogs() -> dict[str, str]:
    """This fork's .po files as committed (a language new from upstream has none to put back)."""
    names = git("ls-tree", "-r", "--name-only", "HEAD", "--", "lang").split()
    return {p: git("show", "HEAD:" + p) for p in names if p.endswith(".po") and "LC_MESSAGES" not in p}


def translations(before: dict[str, str] | None = None) -> None:
    """Rebuild the catalogs (the template gets the fork's own texts, empty in upstream's .po files),
    put the fork's translations back from HEAD where they are empty, and compile again."""
    if before is None:
        before = head_catalogs()
    run("uv", "run", "python", "-m", "unclefarmer", "--strings")
    print("Fork translations put back: %d" % restore_translations(before))
    run("uv", "run", "python", "-m", "unclefarmer", "--strings")
    git("add", "lang")


def merge(theirs: str) -> None:
    if git("status", "--porcelain").strip():
        sys.exit("There are uncommitted changes: commit or stash them first.")
    report(theirs)
    before = head_catalogs()
    r = subprocess.run(["git", "merge", "--no-ff", "--no-commit", theirs], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    left = conflicted()
    for path in git("diff", "--name-only", "--cached", "--diff-filter=A").split("\n") + left:
        if path and FORK_DROPPED.match(path):
            git("rm", "-q", "-f", "--", path)
            print("  left out (upstream's updater): %s" % path)
    for path in FORK_OWNED:
        if git("ls-tree", "HEAD", "--", path).strip():
            git("checkout", "HEAD", "--", path)
            git("add", "--", path)
    left = conflicted()
    for path in left:
        if path in OURS or path == "uv.lock":
            git("checkout", "--ours", "--", path)
        elif REGENERATED.match(path):
            git("checkout", "--theirs", "--", path)
        else:
            continue
        git("add", "--", path)
    if "uv.lock" in left or "pyproject.toml" in left:
        run("uv", "lock")
        git("add", "uv.lock")
    theirs_deps = git("diff", git("merge-base", "HEAD", theirs).strip(), theirs, "--", "pyproject.toml").strip()
    if theirs_deps:
        print("\nUpstream changed pyproject.toml (kept as this fork has it): carry over what applies, then\n"
              "`uv lock`:\n" + theirs_deps)
    still = conflicted()
    if still:
        print("\nThe translations are rebuilt once the code merges: settle the files below, then run\n"
              "  uv run python sync_upstream.py translations")
    else:
        translations(before)
    settled = sorted(set(left) - set(still))
    print("\nSettled: %s" % (", ".join(settled) or "nothing"))
    for path in ("README.md", "CONTRIBUTING.md"):
        if path in settled:
            print("  %s kept as this fork has it: carry over any new facts from %s's version by hand"
                  % (path, theirs))
    print("Still to settle by hand: %s" % (", ".join(still) or "nothing"))
    print("\nThen: check the MCP tools against what upstream added (the MCP check line above, and FORK.md),"
          "\nuv run pytest tests/test_fork.py tests/test_mcp.py, uv run python check.py, and commit.")


def main() -> None:
    if sys.argv[1:] == ["translations"]:
        translations()
        return
    theirs = fetch()
    if sys.argv[1:] == ["merge"]:
        merge(theirs)
    elif not sys.argv[1:]:
        report(theirs)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
