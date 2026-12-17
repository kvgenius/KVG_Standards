#!/usr/bin/env python3
"""Sync the managed Agent Board block into each in-scope repo's CLAUDE.md.

See agent-board.md. Stdlib only; talks to GitHub through the `gh` CLI, which
reads GH_TOKEN from the environment.

  python scripts/sync_agent_board.py --dry-run        # print planned changes only
  python scripts/sync_agent_board.py                  # open/refresh PRs

Idempotent: a repo whose block is already current gets no PR and no commit.
Text outside the START/END markers is never modified.
"""
import argparse
import base64
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "<!-- kvg-standards:agent-board:start -->"
END = "<!-- kvg-standards:agent-board:end -->"
BRANCH = "kvg-standards/agent-board"
TARGET = "CLAUDE.md"
PR_TITLE = "Sync Agent Board block into CLAUDE.md"


def apply_block(old, block):
    """Return `old` with the managed block inserted or refreshed.

    Raises ValueError if the markers are present but malformed.
    """
    crlf = "\r\n" in old
    text = old.replace("\r\n", "\n")
    block = block.strip("\n")
    n_start, n_end = text.count(START), text.count(END)
    if n_start != n_end or n_start > 1:
        raise ValueError(f"malformed markers (start={n_start}, end={n_end})")
    if n_start == 1:
        i, j = text.index(START), text.index(END)
        if j < i:
            raise ValueError("end marker before start marker")
        new = text[:i] + block + text[j + len(END):]
    elif text.strip() == "":
        new = block + "\n"
    else:
        new = text.rstrip("\n") + "\n\n" + block + "\n"
    return new.replace("\n", "\r\n") if crlf else new


def gh(*args, stdin=None, check=True):
    r = subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r


def api(path, method="GET", body=None, check=True):
    args = ["api", path, "-X", method]
    if body is not None:
        args += ["--input", "-"]
    r = gh(*args, stdin=json.dumps(body) if body is not None else None, check=check)
    return r, (json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None)


def read_repos(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            out.append(line)
    return out


def get_file(repo, ref):
    r, data = api(f"repos/{repo}/contents/{TARGET}?ref={ref}", check=False)
    if r.returncode != 0:
        if "Not Found" in r.stderr or "404" in r.stderr:
            return None, None
        raise RuntimeError(r.stderr.strip())
    return base64.b64decode(data["content"]).decode("utf-8"), data["sha"]


def sync_repo(repo, block, dry_run):
    _, info = api(f"repos/{repo}")
    if info.get("archived"):
        return "skipped (archived)"
    base = info["default_branch"]
    old, _sha = get_file(repo, base)
    new = apply_block(old or "", block)
    if old is not None and new == old:
        return "up to date"
    action = "create CLAUDE.md" if old is None else "update managed block"
    if dry_run:
        return f"WOULD {action} on {base}"

    _, head = api(f"repos/{repo}/git/ref/heads/{base}")
    base_sha = head["object"]["sha"]
    r, _ = api(f"repos/{repo}/git/ref/heads/{BRANCH}", check=False)
    if r.returncode == 0:
        # Branch left from an earlier run: rebuild it from the current base.
        api(f"repos/{repo}/git/refs/heads/{BRANCH}", "PATCH", {"sha": base_sha, "force": True})
    else:
        api(f"repos/{repo}/git/refs", "POST", {"ref": f"refs/heads/{BRANCH}", "sha": base_sha})
    _, bsha = get_file(repo, BRANCH)
    body = {
        "message": "Sync Agent Board block into CLAUDE.md\n\nManaged by KVG_Standards (agent-board.md).",
        "content": base64.b64encode(new.encode("utf-8")).decode("ascii"),
        "branch": BRANCH,
    }
    if bsha:
        body["sha"] = bsha
    api(f"repos/{repo}/contents/{TARGET}", "PUT", body)

    owner = repo.split("/")[0]
    _, prs = api(f"repos/{repo}/pulls?state=open&head={owner}:{BRANCH}")
    if prs:
        return f"{action}: refreshed open PR {prs[0]['html_url']}"
    _, pr = api(f"repos/{repo}/pulls", "POST", {
        "title": PR_TITLE,
        "head": BRANCH,
        "base": base,
        "body": (
            "Adds or refreshes the managed Agent Board block in `CLAUDE.md` so cloud "
            "Claude Code sessions (which only see this repo's own files) post handoffs "
            "on the Agent Board.\n\nOnly the text between the "
            f"`{START}` and `{END}` markers is managed; nothing else in the file is "
            "touched. Source: [agent-board.md](https://github.com/kvgenius/KVG_Standards/blob/main/agent-board.md).\n\n"
            "🤖 Generated with [Claude Code](https://claude.com/claude-code)"
        ),
    })
    return f"{action}: opened {pr['html_url']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print planned changes, change nothing")
    ap.add_argument("--repos-file", default=str(ROOT / "agent-board-repos.txt"))
    ap.add_argument("--block-file", default=str(ROOT / "templates" / "agent-board-block.md"))
    ap.add_argument("--only", help="comma-separated owner/repo subset")
    a = ap.parse_args()

    block = Path(a.block_file).read_text(encoding="utf-8")
    if block.count(START) != 1 or block.count(END) != 1:
        sys.exit("block file must contain exactly one start and one end marker")
    repos = read_repos(Path(a.repos_file))
    if a.only:
        want = set(a.only.split(","))
        repos = [r for r in repos if r in want]
    failed = 0
    for repo in repos:
        try:
            print(f"{repo}: {sync_repo(repo, block, a.dry_run)}", flush=True)
        except Exception as e:  # keep going; report at the end
            failed += 1
            print(f"{repo}: ERROR {e}", flush=True)
    print(f"\n{len(repos)} repos, {failed} errors{' (dry run)' if a.dry_run else ''}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
