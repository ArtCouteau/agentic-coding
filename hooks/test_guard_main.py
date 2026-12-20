"""Cases for guard-main.py: each feeds a hook payload and checks allow or block."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).with_name("guard-main.py")
P = "pu" + "sh"  # keep the word out of the command line that runs this file


def sh(*args: str, cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def setup(root: Path) -> dict[str, Path]:
    remote = root / "remote.git"
    sh("git", "init", "-q", "--bare", "-b", "main", str(remote), cwd=root)
    on_main = root / "on-main"
    sh("git", "clone", "-q", str(remote), str(on_main), cwd=root)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x", cwd=on_main)
    sh("git", P, "-q", "origin", "main", cwd=on_main)
    on_feature = root / "on-feature"
    sh("git", "clone", "-q", str(remote), str(on_feature), cwd=root)
    sh("git", "switch", "-q", "-c", "feature", cwd=on_feature)
    sh("git", P, "-q", "origin", "HEAD:merged", cwd=on_main)
    sh("git", P, "-q", "origin", "HEAD:stale", cwd=on_main)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "y", cwd=on_feature)
    sh("git", P, "-q", "origin", "HEAD:unmerged", cwd=on_feature)
    sh("git", "fetch", "-q", "origin", cwd=on_feature)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "z", cwd=on_main)
    sh("git", P, "-q", "origin", "HEAD:stale", cwd=on_main)
    sh("git", "reset", "-q", "--hard", "HEAD~1", cwd=on_main)
    tracks_main = root / "tracks-main"
    sh("git", "clone", "-q", str(remote), str(tracks_main), cwd=root)
    sh("git", "switch", "-q", "-c", "topic", "--track", "origin/main", cwd=tracks_main)
    sh("git", "config", "push.default", "upstream", cwd=tracks_main)
    aliased = root / "aliased"
    sh("git", "clone", "-q", str(remote), str(aliased), cwd=root)
    sh("git", "switch", "-q", "-c", "feature", cwd=aliased)
    sh("git", "config", "alias.up", P + " origin HEAD", cwd=aliased)
    matching = root / "matching"
    sh("git", "clone", "-q", str(remote), str(matching), cwd=root)
    sh("git", "switch", "-q", "-c", "feature", cwd=matching)
    sh("git", "config", P + ".default", "matching", cwd=matching)
    plain = root / "plain"
    plain.mkdir()
    return {"main": on_main, "feature": on_feature, "tracks": tracks_main, "aliased": aliased, "matching": matching, "plain": plain}


def run(command: str, cwd: Path) -> bool:
    payload = json.dumps({"tool_input": {"command": command}, "cwd": str(cwd)})
    result = subprocess.run([sys.executable, str(HOOK)], input=payload, text=True, capture_output=True)
    return result.returncode == 0


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        d = setup(Path(tmp))
        m, f, t, a, p = d["main"], d["feature"], d["tracks"], d["aliased"], d["plain"]
        cases = [
            # (description, cwd, command, allowed?)
            ("feature branch from its repo", f, f"git {P} origin feature", True),
            ("feature branch, -u", f, f"git {P} -u origin feature", True),
            ("feature branch from a repo on main via -C", m, f"git -C {f} {P} -u origin feature", True),
            ("feature branch from a non-git cwd via -C", p, f"git -C {f} {P} origin feature", True),
            ("bare push of a feature branch", f, f"git {P}", True),
            ("cd into a feature repo, bare push", p, f"cd {f} && git {P}", True),
            ("HEAD of a feature branch", m, f"git -C {f} {P} origin HEAD", True),
            ("explicit refspec to another branch", f, f"git {P} origin feature:review", True),
            ("text that mentions the word", m, f"grep -n '{P}' notes.md", True),
            ("git config naming the setting", m, f"git config --get {P}.default", True),
            ("gh command", m, "gh pr create --title x --body y", True),
            ("main, named", f, f"git {P} origin main", False),
            ("main via refs/heads", f, f"git {P} origin HEAD:refs/heads/main", False),
            ("bare push from a repo on main", m, f"git {P}", False),
            ("bare push via -C from a non-git cwd", p, f"git -C {m} {P}", False),
            ("cd then bare push, cwd on feature", f, f"cd {m} && git {P}", False),
            ("HEAD of a repo on main via -C", f, f"git -C {m} {P} origin HEAD", False),
            ("upstream maps topic to main", p, f"git -C {t} {P}", False),
            ("master named", f, f"git {P} origin feature:master", False),
            ("force flag", f, f"git {P} --force origin feature", False),
            ("short force in a group", f, f"git {P} -uf origin feature", False),
            ("force-with-lease", f, f"git {P} --force-with-lease origin feature", False),
            ("forced refspec", f, f"git {P} origin +feature", False),
            ("delete refspec of a merged branch", f, f"git {P} origin :merged", True),
            ("delete flag, merged branch", f, f"git {P} --delete origin merged", True),
            ("short delete flag, merged branch", f, f"git {P} -d origin merged", True),
            ("delete refspec of a branch not on the remote", f, f"git {P} origin :feature", False),
            ("delete flag, branch not on the remote", f, f"git {P} -d origin feature", False),
            ("delete of an unmerged branch", f, f"git {P} origin :unmerged", False),
            ("delete of a branch moved since the fetch", f, f"git {P} origin :stale", False),
            ("delete of main", f, f"git {P} origin :main", False),
            ("delete flag, main", f, f"git {P} --delete origin main", False),
            ("delete grouped with force", f, f"git {P} -df origin merged", False),
            ("delete grouped with another flag", f, f"git {P} -ud origin merged", False),
            ("delete with no branch", f, f"git {P} -d origin", False),
            ("mirror", f, f"git {P} --mirror origin", False),
            ("all branches", f, f"git {P} --all origin", False),
            ("variable path", p, f"git -C $NOWHERE {P}", False),
            ("inside bash -c", f, f"bash -c 'git {P} origin main'", False),
            ("inside a substitution", f, f"echo $(git {P} origin feature)", False),
            ("alias that pushes", a, "git up", False),
            ("matching mode, bare", d["matching"], f"git {P}", False),
            ("matching mode, explicit feature", d["matching"], f"git {P} origin feature", True),
            ("env prefix, main", f, f"GIT_TRACE=1 git {P} origin main", False),
        ]
        failures = 0
        for description, cwd, command, allowed in cases:
            got = run(command, cwd)
            mark = "ok  " if got == allowed else "FAIL"
            failures += got != allowed
            print(f"{mark} {'allow' if allowed else 'block':5}  {description}")
        print(f"{len(cases) - failures}/{len(cases)} passed")
        return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
