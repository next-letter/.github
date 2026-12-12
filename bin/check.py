#!/usr/bin/env python3
"""The check of this repository, run by the local gate before every push (.githooks/check.conf).

This repository is public, and what it holds is shown on the organization's profile and, for the files GitHub treats
as defaults, on every repository of the organization. So the check looks for what must never reach it:

1. every relative link and image of every Markdown file points at a file that exists;
2. nothing that looks like a secret, in any text file;
3. nothing that looks internal, in any text file: an e-mail address, an issue identifier, a private address, a path of
   someone's machine, a link to a tool the public cannot open;
4. every SVG is inert: no script, no event handler, no link or image loaded from outside the file;
5. no pull request or issue template: in this repository they would become the default of every repository.

It reads patterns, not meaning: a sentence that says too much passes it. A person reads every change before it merges.
Exit 0 when nothing is found, 1 with one line per finding.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
TEXT = (".md", ".svg", ".yml", ".yaml", ".txt", ".py", ".conf", ".sh", ".json")
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|(?:src|srcset|href)=\"([^\"]+)\"")
SECRETS = {
    "a GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}"),
    "a private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "an API key": re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "a webhook address": re.compile(r"(?i)(?:discord(?:app)?\.com/api/webhooks|hooks\.slack\.com/services)/\S+"),
}
INTERNAL = {
    "an e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"),
    "an issue identifier": re.compile(r"\b[A-Z]{2,6}-\d+\b"),
    "a private address": re.compile(r"(?i)\b(?:localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|[a-z0-9-]+\.ts\.net)\b"),
    "a path of a machine": re.compile(r"(?:/home/|/Users/|C:\\Users\\)[A-Za-z0-9._-]+"),
    "a link the public cannot open": re.compile(r"(?i)\blinear\.app/|\bclaude\.ai/|\bnotion\.so/|\bdocs\.google\.com/"),
}
# What the patterns above may match in this repository's own machinery: this file holds the patterns themselves.
ALLOWED = {"bin/check.py": tuple(INTERNAL) + tuple(SECRETS)}
NOT_AN_ISSUE = {"UTF-8", "UTF-16", "ISO-8601", "SHA-256", "SHA-1", "RFC-9457"}
SVG_ACTIVE = re.compile(r"(?i)<script|<foreignObject|\son[a-z]+\s*=|javascript:|<iframe|<embed|<object")
SVG_OUTSIDE = re.compile(r"(?i)(?:href|src)\s*=\s*\"(?!#)[^\"]*\"|url\(\s*['\"]?(?!#)[a-z]+:")
TEMPLATES = re.compile(r"(?i)(?:^|/)(?:pull_request_template(?:\.md|/)|ISSUE_TEMPLATE/|DISCUSSION_TEMPLATE/)")


def tracked():
    try:
        out = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, text=True)
        names = [name for name in out.stdout.split("\0") if name] if out.returncode == 0 else []
    except OSError:  # no git in the check's image
        names = []
    if not names:  # an archive with no git folder: read the tree itself
        for folder, folders, files in os.walk(ROOT):
            folders[:] = [f for f in folders if f != ".git"]
            names += [os.path.relpath(os.path.join(folder, f), ROOT) for f in files]
    return sorted(names)


def main():
    problems = []
    for name in tracked():
        if TEMPLATES.search(name):
            problems.append(f"{name}: a template here would become the default of every repository of the organization")
        if not name.endswith(TEXT) and os.path.basename(name) != "check.Containerfile":
            continue
        with open(os.path.join(ROOT, name), encoding="utf-8", errors="replace") as f:
            text = f.read()
        allowed = ALLOWED.get(name, ())
        for number, line in enumerate(text.splitlines(), 1):
            for what, pattern in {**SECRETS, **INTERNAL}.items():
                if what in allowed:
                    continue
                for found in pattern.finditer(line):
                    if what == "an issue identifier" and found.group(0) in NOT_AN_ISSUE:
                        continue
                    problems.append(f"{name}:{number}: {what}: {found.group(0)[:60]}")
        if name.endswith(".svg"):
            if SVG_ACTIVE.search(text):
                problems.append(f"{name}: an SVG here carries no script, no event handler and no embedded document")
            if SVG_OUTSIDE.search(text):
                problems.append(f"{name}: an SVG here loads nothing from outside itself")
        if name.endswith(".md"):
            for found in LINK.finditer(text):
                for target in (found.group(1) or found.group(2) or "").split(","):
                    target = target.strip().split(" ")[0]
                    if not target or target.startswith(("#", "mailto:")):
                        continue
                    if re.match(r"(?i)^[a-z][a-z0-9+.-]*:", target):
                        if not target.lower().startswith("https://"):
                            problems.append(f"{name}: a link that is not https: {target[:80]}")
                        continue
                    path = os.path.normpath(os.path.join(os.path.dirname(name), target.split("#")[0].split("?")[0]))
                    if path.startswith("..") or not os.path.exists(os.path.join(ROOT, path)):
                        problems.append(f"{name}: the link {target[:80]} points at no file of this repository")
    for line in problems:
        print(f"check: {line}")
    print("check: ok" if not problems else f"check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
