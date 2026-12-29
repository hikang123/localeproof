# Contributing to LocaleProof

We welcome questions, documentation fixes, test cases and focused code changes. Please use English for issues, pull requests and review discussions. Short, plain sentences are welcome.

## Start here

Compare two small JSON catalogs. Open `demo.html` locally and switch between the broken and fixed examples, or run the CLI below.

## Report a problem or propose an idea

[Open an issue](https://github.com/hikang123/localeproof/issues/new) with a short title. Include a minimal source/target pair, the placeholder syntax, and the finding you expected. For browser issues, include the browser version. Use invented text. Keep credentials, personal details and customer data out of public reports.

Use Python 3.9+ for the CLI and Node.js 18+ for the optional demo checks.

## Submit a pull request

1. Fork the repository, clone your fork and create a branch with `git switch -c improve-example`.
2. Make one focused change. Add a regression case for a behavior change and update any affected examples.
3. Run these checks from the repository root. Mention any you could not run and why.

```sh
python3 -m unittest -v
node test_demo.cjs
```

4. Review your diff, commit the relevant files and push your branch to your fork.
5. [Open a pull request](https://github.com/hikang123/localeproof/compare) against `main`. Explain the problem, the change and how someone else can verify it. Link any related issue.
