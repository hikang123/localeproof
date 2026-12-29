# LocaleProof

[Contribute in English](CONTRIBUTING.md) · [Open an issue](https://github.com/hikang123/localeproof/issues/new) · [Browse pull requests](https://github.com/hikang123/localeproof/pulls)

[Download the offline checker](https://raw.githubusercontent.com/hikang123/localeproof/main/demo.html) · [Example catalogs](examples) · [Report a parsing issue](https://github.com/hikang123/localeproof/issues/new)

Save the link as `demo.html` and open it in a modern browser. The sample starts with three issues. Click **Load fixed sample** to see how reordering variables can preserve a valid translation. Then drop in your own JSON using the file pickers. No server required.

| Message | Finding | Suggested edit |
| --- | --- | --- |
| `/shop/buy` | Missing `{item}` | `Spend {coins} coins on {item}` |
| `/shop/cancel` | Missing key | Add `Cancel` |
| `/welcome` | Blank | Restore `Hello, {{player}}!` |

The browser checks one pair at a time. Its JSON export omits filenames and input errors may include snippets. Use the Python CLI for batch checks. Run `node test_demo.cjs` to smoke-test the browser logic with Node 18+.

If this caught a release bug, star the project to find it again or share a minimal, anonymized test case.

**Catch broken JSON translations before your game or app ships.**

A translator moves `{coins}` before `{item}` in a British English variant. That's fine.
They accidentally drop `{item}`. Now the player can't tell what they're buying.

LocaleProof checks every message against a source catalog. Run it locally, fail
a build on regressions, or send a self-contained HTML report to a reviewer.
No account, network calls or runtime dependencies. Python 3.9+ · MIT.

## Try it in a minute

```sh
git clone https://github.com/hikang123/localeproof.git
cd localeproof
python3 localeproof.py examples/en.json examples/en-GB.json
# 0 issues
python3 localeproof.py examples/en.json examples/broken.json
```

The second check intentionally exits with status 1.

```text
examples/broken.json  placeholder  /shop/buy  Expected {coins} {item}, got {coins}
examples/broken.json  missing  /shop/cancel  Add translation
examples/broken.json  blank  /welcome  Fill empty translation
3 issues
```

## Review a release

```sh
python3 localeproof.py examples/en.json examples/en-GB.json examples/broken.json --format html > review.html
```

Open `review.html` in a browser. Reports list file paths, keys, placeholder
names and diagnostic details. Review these before sharing. The tool never
edits your catalogs. Redirect output to a new file, never an input file.

To install the command in an active virtual environment, run `python -m pip install .`
from this directory. For a build with separate locale files, use:

```sh
localeproof locales/en.json locales/en-GB.json locales/en-US.json --strict --format json
```

| Exit | Meaning |
| --- | --- |
| 0 | All requested checks passed |
| 1 | Missing, blank, mismatched or (with `--strict`) extra keys |
| 2 | Invalid input or command. Check syntax, duplicate keys and file paths |

JSON output is an array of `file`, `key`, `kind` and `note` records.
Keys use JSON Pointer escaping, so `/shop/buy` and `/shop~1buy` are distinct.
A bad source stops comparison. A bad target is reported alongside other targets.

## What gets checked

- Flat or nested UTF-8 JSON objects with string leaves. Arrays and non-string
  values are rejected. Empty objects contain no messages.
- Named and indexed placeholders such as `{name}`, `{0}`, `${id}`, `{{ player }}`
  and `%1$s` may move, but their spelling, syntax and counts must match.
- Unnumbered `%s`, `%d`, `%i` and `%f` retain their order. `%%` is literal.
- Whitespace-only targets fail when the source has visible text.

This is a token check. ICU plural grammar, formatting flags, literal brace
escaping and framework-specific syntax can produce missed or spurious findings.
It cannot judge translation quality or screen layout.

## Contribute

Run `python3 -m unittest -v`. For a new placeholder dialect, [open an issue](https://github.com/hikang123/localeproof/issues/new)
with a tiny synthetic source, target and expected result. Please keep private
translation files out of public issues.

[MIT license](LICENSE)
