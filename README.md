# Review Sentinel

Review Sentinel is a local CLI that turns a patch and optional test log into a
maintainer review checklist. It is meant to help open-source maintainers make a
consistent first pass over pull requests before spending deep review time.

The project is deliberately offline-first:

- Parses unified diffs without calling GitHub.
- Flags high-churn changes, missing tests, dependency updates, migrations,
  generated files, and security-sensitive paths.
- Reads test logs and surfaces failures or missing test evidence.
- Emits Markdown or JSON suitable for PR comments or maintainer notes.

## Install

```bash
python -m pip install -e .
```

No runtime dependencies are required beyond Python 3.11+.

## Usage

```bash
python -m review_sentinel examples/sample.patch --tests examples/test.log
python -m review_sentinel examples/sample.patch --format json
```

The CLI accepts any unified diff:

```bash
git diff main...HEAD > pr.patch
python -m review_sentinel pr.patch --tests test-output.log > review.md
```

## Roadmap

- GitHub Actions integration that posts the checklist as an artifact.
- Maintainer policy files for project-specific risk rules.
- LLM-assisted review summaries for large diffs.
- Optional GitHub PR adapter with explicit token handling.

## Development

```bash
python -m unittest discover -s tests
python -m review_sentinel examples/sample.patch --tests examples/test.log
```

## License

MIT
