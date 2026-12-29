"""Offline release checks for JSON translation catalogs."""
import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

VERSION = "0.1.0"
TOKEN = re.compile(
    r"\{\{\s*[\w.-]+\s*\}\}|\$?\{[\w.-]+\}|%%|%(?:\d+\$)?[sdif]"
)


class Pairs(list):
    """Preserve duplicate keys and distinguish objects from arrays."""


def catalog(path):
    messages = {}

    def visit(value, pointer):
        if isinstance(value, Pairs):
            seen = set()
            for key, child in value:
                key.encode("utf-8")
                location = pointer + "/" + key.replace("~", "~0").replace("/", "~1")
                if key in seen:
                    raise ValueError(f"duplicate key at {location}")
                seen.add(key)
                visit(child, location)
        elif isinstance(value, str) and pointer:
            value.encode("utf-8")
            messages[pointer] = value
        else:
            raise ValueError(f"expected object or message at {pointer or 'root'}")

    visit(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=Pairs), "")
    return messages


def tokens(text):
    named, sequential = Counter(), []
    for match in TOKEN.finditer(text):
        token = match.group()
        if token == "%%":
            continue
        if token.startswith("%") and len(token) == 2:
            sequential.append(token)
        else:
            named[re.sub(r"\s+", "", token)] += 1
    return sorted(named.elements()) + sequential


def compare(source, target, strict):
    for key in sorted(source.keys() | target.keys()):
        if key not in source:
            if strict:
                yield key, "extra", "Remove or add to source"
        elif key not in target:
            yield key, "missing", "Add translation"
        elif source[key].strip() and not target[key].strip():
            yield key, "blank", "Fill empty translation"
        else:
            expected, actual = tokens(source[key]), tokens(target[key])
            if expected != actual:
                want = " ".join(expected) or "(none)"
                got = " ".join(actual) or "(none)"
                yield key, "placeholder", f"Expected {want}, got {got}"


def report(rows, count):
    issues = "issue" if len(rows) == 1 else "issues"
    files = "file" if count == 1 else "files"
    out = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LocaleProof • Translation review</title>
<style>
body{margin:6% auto;padding:0 5%;max-width:1060px;background:#f6f7f2;color:#182e33;
font:16px/1.55 system-ui,sans-serif}header{border-top:5px solid #136751;padding:18px 0;
letter-spacing:.16em;font-weight:750;color:#136751}h1{font-size:clamp(30px,5vw,56px);
letter-spacing:-.045em;margin:.3em 0}article{background:white;border:1px solid #d7dfda;
border-radius:12px;padding:20px;margin:12px 0;overflow-wrap:anywhere;break-inside:avoid}
b{color:#943012;background:#ffebde;padding:4px 9px;border-radius:5px;margin-right:10px}
code{font-size:15px}p{margin:12px 0 0}small{color:#536864}</style>
<header>LOCALEPROOF / TRANSLATION REVIEW</header>""",
           f"<h1>{len(rows)} {issues} · {count} target {files}</h1>"]
    for item in rows:
        file, key, kind, note = (html.escape(item[k]) for k in ("file", "key", "kind", "note"))
        out.append(f"<article><b>{kind}</b><small>{file}</small>"
                   f"<p><code>{key}</code></p><p>{note}</p></article>")
    return "\n".join(out) + "</html>"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("targets", type=Path, nargs="+")
    parser.add_argument("--strict", action="store_true", help="also flag extra keys")
    parser.add_argument("--format", choices=["text", "json", "html"], default="text")
    parser.add_argument("--version", action="version", version=VERSION)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    rows = []

    def add(file, key, kind, note):
        rows.append(dict(file=str(file), key=key, kind=kind, note=note))

    status = 0
    for index, path in enumerate([args.source, *args.targets]):
        try:
            messages = catalog(path)
        except (ValueError, OSError, RecursionError) as exc:
            add(path, "", "input", str(exc))
            status = 2
            if not index:
                break
            continue
        if not index:
            source = messages
            continue
        for issue in compare(source, messages, args.strict):
            add(path, *issue)
            status = max(status, 1)

    if args.format == "json":
        print(json.dumps(rows, indent=2))
    elif args.format == "html":
        print(report(rows, len(args.targets)))
    else:
        for row in rows:
            print("{file}  {kind}  {key}  {note}".format(**row))
        print(f"{len(rows)} issues")
    return status


if __name__ == "__main__":
    sys.exit(main())
