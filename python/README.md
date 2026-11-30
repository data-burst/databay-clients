# databurst-cli

The SDK and the `databurst` command for a [Databurst](https://databurst.tech) server. The agent skill that
ships with it lets an agent such as Claude Code drive the server through the command.

Needs Python 3.12 or newer, on Linux or macOS. The package is `databurst-cli`; the `databurst` project on
PyPI is unrelated.

```bash
uv tool install "git+https://github.com/data-burst/databurst-clients#subdirectory=python"
databurst login --server https://<host>
databurst skill install --target claude
```

Install, sign in and releases: [docs/cli.md](https://github.com/data-burst/databurst-clients/blob/main/docs/cli.md).
Changes: [CHANGELOG.md](https://github.com/data-burst/databurst-clients/blob/main/python/CHANGELOG.md).

Licensed under Apache-2.0: see the `LICENSE` file in the package.
