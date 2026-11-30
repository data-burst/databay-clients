"""``databurst sql``: the curated command for ``POST /api/configstore/sql/execute``."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import click

from databurst_cli.cli.common import call_once, common_options, result_envelope

SQL_HELP = """Run one read-only statement and print its rows.

\b
The statement is the argument, or the text of --file PATH (--file - reads
stdin), or stdin when neither is given and stdin is not a terminal.
\b
JSON prints the server's answer (columns, rows, row_count, truncated,
warnings); a table or CSV prints the rows under their column names.

\b
Example:
  databurst sql --db <db_uuid> "select count(*) from analytics.orders\""""


def _statement(argument: str | None, path: str | None) -> str:
    from databurst_cli.errors import DataburstUsageError  # noqa: PLC0415

    if argument is not None and path is not None:
        raise DataburstUsageError("pass the statement as the argument or with --file, not both")
    if argument is not None:
        text = argument
    elif path == "-" or (path is None and not sys.stdin.isatty()):
        text = sys.stdin.read()
    elif path is not None:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            raise DataburstUsageError(f"--file {path}: {exc.strerror}") from None
    else:
        raise DataburstUsageError("pass the statement as the argument, with --file PATH, or on stdin")
    if not text.strip():
        raise DataburstUsageError("the statement is empty")
    return text.strip()


@click.command("sql", help=SQL_HELP, short_help="Run one read-only SQL statement")
@click.argument("statement", required=False)
@click.option("--file", "file", default=None, metavar="PATH", help="read the statement from a file, or - for stdin")
@click.option(
    "--db", "db", default=None, metavar="DB_UUID", help="the warehouse to run against (default: the org's default)"
)
@click.option("--project", default=None, help="the project to act in (default: the active project)")
@common_options
@click.pass_context
def sql(
    ctx: click.Context,
    statement: str | None,
    file: str | None,
    db: str | None,
    project: str | None,
    **values: Any,  # noqa: ANN401
) -> None:
    from databurst_cli.cli.output import emit_grid  # noqa: PLC0415
    from databurst_cli.invoke import CallValues  # noqa: PLC0415
    from databurst_cli.operations.sql import SQL_EXECUTE  # noqa: PLC0415

    query = _statement(statement, file)
    body: dict[str, Any] = {"query": query}
    if db is not None:
        body["db_uuid"] = db
    call = CallValues(body=body, has_body=True, project_flag=project)
    console, result = call_once(ctx, values, SQL_EXECUTE, call)
    answer = result.parsed
    if answer.truncated:
        console.notice(
            "truncated",
            f"the server returned the first {answer.row_count} rows",
            only_on_terminal=console.output == "json",
        )
    for warning in answer.warnings or []:
        console.notice("warning", f"{warning.code}: {warning.message}", only_on_terminal=console.output == "json")
    emit_grid(console, result_envelope(result), list(answer.columns), [list(row) for row in answer.rows])
