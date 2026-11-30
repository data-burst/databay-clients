"""
Commands written by hand, for work no single operation does: local state, sign-in, curated flows.

Each entry is ``command -> (module, attribute, summary)``. A one-word command sits beside the
generated nouns; ``"<noun> <verb>"`` adds a verb to that generated noun (``project use``). The root
group imports the module only when the command, or its noun, runs. An operation declared
``agent_shape="curated:<command>"`` gets no generated command; its command belongs here.
"""

HANDWRITTEN: dict[str, tuple[str, str, str]] = {
    "login": ("databurst_cli.cli.auth", "login", "Sign in and save a profile"),
    "logout": ("databurst_cli.cli.auth", "logout", "Sign out: revoke and delete the profile's credential"),
    "profile": ("databurst_cli.cli.profile", "profile", "Switch between and list profiles"),
    "status": ("databurst_cli.cli.profile", "status", "Who and where: profile, server, user, org, project, skill"),
    "skill": ("databurst_cli.cli.skill", "skill", "Install the agent skill for Claude Code or Codex"),
    "org switch": ("databurst_cli.cli.org", "org_switch", "Make another organization active and refresh the token"),
    "project use": ("databurst_cli.cli.profile", "project_use", "Set the profile's active project"),
    "pipe wait": (
        "databurst_cli.cli.pipe_wait",
        "pipe_wait",
        "Wait until a pipe is active or its table is ready to query",
    ),
    "metrics describe": ("databurst_cli.cli.metrics", "describe", "Describe one metric you can query"),
    "metrics query": ("databurst_cli.cli.metrics", "query", "Query one metric by dimensions and time grain"),
    "sql": ("databurst_cli.cli.sql", "sql", "Run one read-only SQL statement"),
}
