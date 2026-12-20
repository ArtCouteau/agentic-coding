#!/usr/bin/env python3
"""PreToolUse guard: no git push to main or master, no force or mirror push, no unmerged delete.

The guard finds what each `git push` in a Bash command would update: the
repository it acts on (`git -C <dir>`, or a `cd <dir>` earlier in the command,
else the session's cwd) and the branch each refspec lands on, asking git when
the push names no refspec. It blocks when a destination is main or master.

A delete (`--delete`, `-d` or a `:branch` refspec) is allowed only for a
branch that is not main or master, whose remote-tracking ref matches the
remote's tip and is an ancestor of another branch of that remote: a merged
branch, whose commits stay reachable.

It fails closed: a push it cannot read (a variable in a path, a push inside
`bash -c` or `$(...)`, an alias, a remote with configured push refspecs) is
blocked with a request for the explicit form `git -C <repo> push <remote> <branch>`.

Exit 0 allows the call; exit 2 blocks it and shows stderr to Claude.
"""

import json
import os
import re
import shlex
import subprocess
import sys

PROTECTED = {"main", "master"}
SEPARATORS = {"&&", "||", ";", "|", "&", "\n", "(", ")"}
EXPLICIT = "Push with the explicit form: git -C <repo> push <remote> <branch>."
# Options of `git push` that take a value as the next argument.
VALUED = {"--repo", "-o", "--push-option", "--receive-pack", "--exec"}
# Options of `git` itself, before the subcommand, that take a value.
GIT_VALUED = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}


class Blocked(Exception):
    """A push the guard refuses, with the reason shown to Claude."""


def main() -> int:
    data = json.load(sys.stdin)
    command = data.get("tool_input", {}).get("command", "") or ""
    cwd = data.get("cwd") or os.getcwd()
    if not re.search(r"\bgit\b", command):
        return 0
    try:
        check(command, cwd)
    except Blocked as reason:
        print(f"Blocked: {reason} Push a feature branch and open a PR.", file=sys.stderr)
        return 2
    return 0


def check(command: str, cwd: str) -> None:
    """Raise Blocked if any git push in the command is refused."""
    if re.search(r"\$\(|`|<\(", command) and re.search(r"\bgit\b[^\n]*\bpush\b", command):
        raise Blocked(f"a git push inside a substitution cannot be checked. {EXPLICIT}")
    lexer = shlex.shlex(command.replace("\\\n", " "), posix=True, punctuation_chars=";&|()")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError as error:
        if not re.search(r"\bpush\b", command):
            return
        raise Blocked(f"the command cannot be parsed ({error}). {EXPLICIT}") from error
    directory = cwd
    for segment in segments(tokens):
        argv = strip_assignments(segment)
        if not argv:
            continue
        if argv[0] == "cd":
            directory = change_directory(directory, argv[1:])
        elif argv[0] == "git":
            check_git(argv[1:], directory)
        elif any(re.search(r"\bgit\b.*\bpush\b", token) for token in argv):
            raise Blocked(f"a git push inside {argv[0]} cannot be checked. {EXPLICIT}")


def segments(tokens: list[str]) -> list[list[str]]:
    """Split the tokens into simple commands at the shell's separators."""
    result: list[list[str]] = [[]]
    for token in tokens:
        if token in SEPARATORS or set(token) <= set(";&|()\n"):
            result.append([])
        else:
            result[-1].append(token)
    return [segment for segment in result if segment]


def strip_assignments(argv: list[str]) -> list[str]:
    """Drop leading VAR=value assignments and an `env` or `command` prefix."""
    index = 0
    while index < len(argv) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", argv[index]):
        index += 1
    if index < len(argv) and argv[index] in ("env", "command", "exec", "nohup", "time"):
        return strip_assignments(argv[index + 1 :])
    return argv[index:]


def change_directory(directory: str, arguments: list[str]) -> str:
    """Follow a `cd`, keeping the directory unknown if it cannot be read."""
    target = arguments[0] if arguments else "~"
    return resolve(directory, target)


def resolve(directory: str, path: str) -> str:
    """Return an absolute path, or an unknown marker if it holds a variable."""
    expanded = os.path.expandvars(os.path.expanduser(path))
    if "$" in expanded:
        return "<unknown>"
    return os.path.normpath(os.path.join(directory, expanded))


def check_git(arguments: list[str], directory: str) -> None:
    """Check one `git ...` command run from directory."""
    index = 0
    while index < len(arguments) and arguments[index].startswith("-"):
        option = arguments[index]
        if option == "-C":
            directory = resolve(directory, arguments[index + 1]) if index + 1 < len(arguments) else "<unknown>"
        if option in ("--git-dir", "--work-tree") or option.startswith(("--git-dir=", "--work-tree=")):
            raise Blocked(f"git {option} cannot be checked. {EXPLICIT}")
        index += 2 if option in GIT_VALUED else 1
    if index >= len(arguments):
        return
    subcommand, rest = arguments[index], arguments[index + 1 :]
    if subcommand != "push":
        alias = git(directory, "config", "--get", f"alias.{subcommand}")
        if alias is not None and re.search(r"\bpush\b", alias):
            raise Blocked(f"the git alias {subcommand!r} pushes and cannot be checked. {EXPLICIT}")
        return
    check_push(rest, directory)


def check_push(arguments: list[str], directory: str) -> None:
    """Check the arguments of one `git push` in directory."""
    if directory == "<unknown>" or not os.path.isdir(directory):
        raise Blocked(f"the repository of this push cannot be found. {EXPLICIT}")
    positional: list[str] = []
    deleting = False
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--":
            positional += arguments[index + 1 :]
            break
        if argument.startswith("--"):
            name = argument.split("=", 1)[0]
            if argument == "--delete":
                deleting = True
                index += 1
                continue
            if name.startswith(("--force", "--delete", "--mirror", "--all", "--branches", "--prune")):
                raise Blocked(f"git push {name} is not allowed.")
            index += 2 if name in VALUED and "=" not in argument else 1
            continue
        if argument.startswith("-") and len(argument) > 1:
            if "f" in argument[1:]:
                raise Blocked(f"git push {argument} (force) is not allowed.")
            if "d" in argument[1:]:
                if argument != "-d":
                    raise Blocked(f"git push {argument} mixes a delete with other options. {EXPLICIT}")
                deleting = True
            index += 2 if argument in VALUED else 1
            continue
        positional.append(argument)
        index += 1
    remote = positional[0] if positional else None
    refspecs = positional[1:]
    if deleting:
        if not refspecs:
            raise Blocked(f"a delete must name its remote and branch. {EXPLICIT}")
        for refspec in refspecs:
            if ":" in refspec or refspec.startswith("+"):
                raise Blocked(f"the delete of {refspec!r} cannot be checked. {EXPLICIT}")
            check_delete(directory, remote, refspec)
        return
    for destination in destinations(directory, remote, refspecs):
        if destination in PROTECTED:
            raise Blocked(f"this push would update {destination} in {directory}.")


def destinations(directory: str, remote: str | None, refspecs: list[str]) -> list[str]:
    """Return the branch names the push would update on the remote."""
    if not refspecs:
        return [default_destination(directory, remote)]
    result: list[str] = []
    for refspec in refspecs:
        if refspec.startswith("+"):
            raise Blocked(f"the forced refspec {refspec!r} is not allowed.")
        if refspec.startswith(":"):
            check_delete(directory, remote, refspec[1:])
            continue
        source, _, target = refspec.partition(":")
        name = target or source
        if name in ("HEAD", "@"):
            name = current_branch(directory)
        result.append(branch_name(name))
    return result


def check_delete(directory: str, remote: str | None, ref: str) -> None:
    """Raise Blocked unless the branch is merged into another branch of the remote."""
    name = branch_name(ref)
    if remote is None or name in PROTECTED or name in ("", "HEAD", "@"):
        raise Blocked(f"deleting {name!r} is not allowed.")
    tracking = f"refs/remotes/{remote}/{name}"
    tip = git(directory, "rev-parse", "--verify", "--quiet", tracking)
    live = git(directory, "ls-remote", remote, f"refs/heads/{name}")
    if tip is None or not live or live.split()[0] != tip:
        raise Blocked(f"{remote}/{name} is unknown or stale here: fetch it before deleting it.")
    refs = git(directory, "for-each-ref", "--format=%(refname)", f"refs/remotes/{remote}/") or ""
    for other in refs.splitlines():
        if other in (tracking, f"refs/remotes/{remote}/HEAD"):
            continue
        if git(directory, "merge-base", "--is-ancestor", tip, other) is not None:
            return
    raise Blocked(f"{remote}/{name} is not merged into another branch of {remote}.")


def default_destination(directory: str, remote: str | None) -> str:
    """Return where a push with no refspec sends the current branch."""
    branch = current_branch(directory)
    remote = remote or git(directory, "config", "--get", f"branch.{branch}.remote") or "origin"
    if git(directory, "config", "--get", "push.default") == "matching":
        raise Blocked(f"push.default=matching may update main. {EXPLICIT}")
    if git(directory, "config", "--get-all", f"remote.{remote}.push") is not None:
        raise Blocked(f"remote {remote!r} has configured refspecs. {EXPLICIT}")
    target = git(directory, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{push}")
    if target is not None and "/" in target:
        return target.split("/", 1)[1]
    return branch


def current_branch(directory: str) -> str:
    """Return the branch checked out in directory."""
    branch = git(directory, "symbolic-ref", "--quiet", "--short", "HEAD")
    if branch is None:
        raise Blocked(f"{directory} is not on a branch. {EXPLICIT}")
    return branch


def branch_name(ref: str) -> str:
    """Return the short branch name of a ref."""
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix) :]
    return ref


def git(directory: str, *arguments: str) -> str | None:
    """Return git's output in directory, or None if it fails."""
    result = subprocess.run(
        ["git", "-C", directory, *arguments], capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else None


if __name__ == "__main__":
    sys.exit(main())
