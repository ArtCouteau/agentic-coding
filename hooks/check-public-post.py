"""PreToolUse hook: block public GitHub posts and commits that match a private pattern."""

import json
import pathlib
import re
import shlex
import sys

PUBLIC = re.compile(
    r"^gh (issue|pr) (create|comment|edit|review|close|merge)\b"
    r"|^gh release (create|edit)\b"
    r"|^gh api (?!graphql\b).*\s(-f|-F|--field|--raw-field|--input|-X ?(POST|PATCH|PUT))\b"
    r"|^gh api graphql\b.*\bmutation\b"
    r"|^git commit\b"
)
OPERATORS = {";", "&&", "||", "|", "&", "(", ")"}
FILE_FLAGS = {"--body-file", "--input", "--file", "--notes-file"}
TEXT_FLAGS = {"--body", "-b", "--title", "-t", "-m", "--message", "--notes", "-n", "--comment", "-c"}
FIELD_FLAGS = {"-f", "-F", "--field", "--raw-field"}


def segments(cmd: str) -> list[list[str]]:
    """Split a shell command into its simple commands, as word lists."""
    lexer = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        tokens = cmd.split()
    out = [[]]
    for token in tokens:
        if token in OPERATORS:
            out.append([])
        else:
            out[-1].append(token)
    return [words for words in out if words]


def published(words: list[str]) -> tuple[list[str], list[str]]:
    """Return the texts one public command publishes, and the body files it could not read."""
    text, files, unread = [], [], []
    for i, word in enumerate(words):
        flag, eq, value = word.partition("=")
        if not eq:
            value = words[i + 1] if i + 1 < len(words) else ""
        if flag in FILE_FLAGS:
            files.append(value)
        elif flag in TEXT_FLAGS:
            text.append(value)
        elif flag in FIELD_FLAGS:
            field = value.partition("=")[2]
            (files if field.startswith("@") else text).append(field.lstrip("@"))
    for f in files:
        path = pathlib.Path(f).expanduser()
        if "$" in f or not path.is_file():
            unread.append(f)
        else:
            text.append(path.read_text(errors="replace"))
    return text, unread


def main() -> int:
    """Exit 2 with the reason on stderr when a public text holds a private pattern."""
    cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    texts, unread = [], []
    for words in segments(cmd):
        while words and re.fullmatch(r"\w+=.*", words[0]):
            words = words[1:]
        if words and PUBLIC.search(" ".join(words)):
            t, u = published(words)
            texts += t
            unread += u
    text = "\n".join(texts)
    if unread:
        print(f"Blocked: cannot read body files {unread}; pass a literal path.", file=sys.stderr)
        return 2
    source = pathlib.Path(__file__).resolve().with_name("private-patterns.txt")
    if not source.is_file():
        print(f"Blocked: {source} is missing; copy private-patterns.example.txt to it.", file=sys.stderr)
        return 2
    lines = source.read_text().splitlines()
    patterns = [line for line in lines if line.strip() and not line.startswith("#")]
    hits = sorted({m.group(0) for pat in patterns for m in re.finditer(pat, text, re.I)})
    if not hits:
        return 0
    print(
        f"Blocked: this public text matches private patterns {hits}. "
        "Rewrite it per 'Public writing' in ~/.claude/CLAUDE.md.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
