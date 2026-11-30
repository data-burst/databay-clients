"""
``databurst org switch``, and the organization ``databurst login`` makes active.

The server stores the active organization and every token names that one. Switching is a write
(``PUT /api/auth/me/active-org``) followed by a token renewal; the new token is checked to name the
organization before the command reports it. An organization is named by its key or its display name.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING, Any

import click

from databurst_cli.cli.common import common_options, console_for
from databurst_cli.cli.handwritten import HANDWRITTEN
from databurst_cli.settings import CLI_COMMAND

if TYPE_CHECKING:
    from databurst_cli.cli.console import Console
    from databurst_cli.invoke import Session
    from databurst_cli.models.org import MyOrganizationOut, MyOrganizationsResponse
    from databurst_cli.profiles import Profile

SWITCH_HELP = """Make ORGANIZATION the active organization and refresh the token.

\b
ORGANIZATION is a key (org-...) or a display name; `databurst org list` shows
both. Every later command acts in that organization. The profile's active
project belongs to the previous organization, so it is cleared.

\b
Example:
  databurst org switch <organization>"""


def list_orgs(session: Session) -> MyOrganizationsResponse:
    from databurst_cli.invoke import CallValues  # noqa: PLC0415
    from databurst_cli.operations.org import ORG_LIST  # noqa: PLC0415

    return session.call(ORG_LIST, CallValues()).parsed


def resolve_org(listing: MyOrganizationsResponse, wanted: str, server: str) -> MyOrganizationOut:
    """The organization ``wanted`` names: a key, else exactly one display name, compared without case."""
    from databurst_cli.errors import DataburstUsageError, api_error  # noqa: PLC0415

    keys = [org.organization for org in listing.organizations]
    by_key = [org for org in listing.organizations if org.organization == wanted]
    if by_key:
        return _usable(by_key[0])
    by_name = [org for org in listing.organizations if org.display_name.casefold() == wanted.casefold()]
    if len(by_name) > 1:
        raise DataburstUsageError(
            f"{len(by_name)} of your organizations are named {wanted!r}; pass the key instead",
            details={"organizations": [org.organization for org in by_name]},
        )
    if not by_name:
        raise api_error(
            "org_not_member",
            f"you belong to no organization {wanted!r} on {server}",
            status=403,
            details={"organization": wanted, "organizations": keys},
        )
    return _usable(by_name[0])


def _usable(org: MyOrganizationOut) -> MyOrganizationOut:
    """``org``, unless it is disabled: no token can name a disabled organization."""
    from databurst_cli.errors import api_error  # noqa: PLC0415

    if not org.enabled:
        raise api_error(
            "org_disabled",
            f"{org.display_name} ({org.organization}) is disabled",
            status=403,
            details={"organization": org.organization},
        )
    return org


def switch_to(
    session: Session, profile: Profile, org: MyOrganizationOut, console: Console, state: dict[str, Any]
) -> dict[str, Any]:
    """
    Store ``org`` as active, renew the profile's token and check it names ``org``.

    A profile whose token comes from ``$DATABURST_TOKEN`` cannot renew it: the switch is stored and
    ``token_refreshed`` is false. The active project is cleared when the token named another organization.
    """
    from databurst_cli.errors import DataburstError  # noqa: PLC0415
    from databurst_cli.invoke import CallValues  # noqa: PLC0415
    from databurst_cli.operations.org import ORG_SWITCH  # noqa: PLC0415
    from databurst_cli.profiles import edit_config  # noqa: PLC0415
    from databurst_cli.settings import ENV_TOKEN  # noqa: PLC0415
    from databurst_cli.stored_token import StoredToken  # noqa: PLC0415

    before = _token_org(session)
    state["sent"] = True
    session.call(ORG_SWITCH, CallValues(body={"organization": org.organization}, has_body=True))
    tokens = session.transport.tokens
    refreshed = isinstance(tokens, StoredToken)
    if refreshed:
        tokens.renewed()
        now = _token_org(session)
        if now != org.organization:
            raise DataburstError(
                f"switched to {org.organization}, but the renewed token names {now or 'no organization'}",
                code="org_not_in_token",
                details={"organization": org.organization, "token_organization": now},
                next_command=f"{CLI_COMMAND} status",
            )
    else:
        console.inform(
            "token_not_refreshed",
            {"organization": org.organization, "auth": profile.auth},
            f"{org.organization} is now your active organization, but ${ENV_TOKEN} still holds a token "
            "for the previous one: get a new token before the next command.",
        )
    cleared = None
    if before != org.organization and profile.active_project is not None:
        cleared = profile.active_project

        def change(data: dict[str, Any]) -> None:
            data["profiles"][profile.name].pop("active_project", None)

        edit_config(change)
    return {
        "profile": profile.name,
        "organization": org.organization,
        "display_name": org.display_name,
        "role": None if org.role is None else str(org.role),
        "token_refreshed": refreshed,
        "cleared_active_project": cleared,
    }


def _token_org(session: Session) -> str | None:
    """The organization the token now names, as the server reads it."""
    from databurst_cli.invoke import CallValues  # noqa: PLC0415
    from databurst_cli.operations.me import ME_GET  # noqa: PLC0415

    me = session.call(ME_GET, CallValues()).parsed
    return me.organization[0] if me.organization else None


def choose_interactively(listing: MyOrganizationsResponse, console: Console) -> MyOrganizationOut:
    """Ask on the terminal which organization to make active."""
    usable = [org for org in listing.organizations if org.enabled]
    lines = ["You belong to several organizations. Which one should be active?"]
    for number, org in enumerate(usable, start=1):
        role = f", {org.role}" if org.role is not None else ""
        lines.append(f"  {number}) {org.display_name} ({org.organization}{role})")
    console.inform("org_choice", {}, "\n".join(lines))
    picked = click.prompt("Organization", type=click.IntRange(1, len(usable)), err=True)
    return usable[picked - 1]


def report_no_usable_org(listing: MyOrganizationsResponse, server: str, console: Console) -> None:
    """Say that no token can name an organization: every one is disabled, or there is none."""
    console.inform(
        "no_usable_org",
        {"organizations": [org.organization for org in listing.organizations]},
        f"You are signed in, but none of your organizations on {server} can be used "
        f"({'every one is disabled' if listing.organizations else 'you belong to none'}). "
        "Create one in the web app, or ask an organization admin to add you.",
    )


def interactive(console: Console) -> bool:
    return sys.stdin.isatty() and console.stderr_tty


@click.command("switch", help=SWITCH_HELP, short_help=HANDWRITTEN["org switch"][2])
@click.argument("organization")
@common_options
@click.pass_context
def org_switch(ctx: click.Context, organization: str, **values: Any) -> None:  # noqa: ANN401
    from databurst_cli.cli.output import emit  # noqa: PLC0415
    from databurst_cli.cli.runner import open_session  # noqa: PLC0415
    from databurst_cli.errors import DataburstUsageError  # noqa: PLC0415

    console, state = console_for(ctx, values)
    session, chosen = open_session(values, console, state)
    state["context"] = {"server": chosen.server, "profile": chosen.name}
    if chosen.auth == "api_key":
        raise DataburstUsageError(
            f"profile {chosen.name} signs in as an org API key, which belongs to one organization"
        )
    try:
        org = resolve_org(list_orgs(session), organization, chosen.server)
        result = switch_to(session, chosen, org, console, state)
    finally:
        session.transport.close()
    emit(console, {"result": result, "next": f"{CLI_COMMAND} status"}, ())
