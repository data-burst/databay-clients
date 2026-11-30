# databurst-clients

Open-source SDKs and the `databurst` CLI for [Databurst](https://databurst.tech) servers, licensed under
Apache-2.0.

| Path | What it holds |
|---|---|
| `python/` | `databurst-cli`: the Python SDK, the `databurst` command and its agent skill |
| `contract/` | the Databurst client contract every client is generated from, copied from the server |
| `docs/cli.md` | install, sign in and release steps |

Install the CLI and sign in:

```bash
uv tool install "git+https://github.com/data-burst/databurst-clients#subdirectory=python"
databurst login --server https://<host>
```

Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).
