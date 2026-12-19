"""Signing in, signing out and the state of the desk."""

from __future__ import annotations

import typer

from shop_cli.output import detail, emit, ok, table, when
from shop_cli.session import Session, api

app = typer.Typer(help="Session and server status.")


@app.command()
def login(
    username: str = typer.Option(..., "--user", "-u", prompt=True),
    password: str = typer.Option(..., prompt=True, hide_input=True),
    server: str | None = typer.Option(None, help="Desk server address, saved for next time."),
    label: str = typer.Option("counter", help="Name of this terminal in the audit log."),
) -> None:
    """Sign in and keep the session token in the profile."""
    profile = Session.profile()
    if server:
        profile.server = server.rstrip("/")
    with api() as client:
        body = client.login(username, password, label)
    profile.token = body["token"]
    profile.username = body["username"]
    path = profile.save()
    ok(f"signed in as {body['username']} ({body['role']}) until {when(body['expires_at'])}")
    typer.echo(f"profile: {path}")


@app.command()
def logout() -> None:
    profile = Session.profile()
    if profile.token:
        with api() as client:
            client.logout()
    profile.token = None
    profile.save()
    ok("signed out")


@app.command()
def whoami() -> None:
    with api() as client:
        me = client.me()
    if emit(me):
        return
    detail(
        "Signed in", [("user", me["username"]), ("name", me["display_name"]), ("role", me["role"])]
    )


@app.command()
def status() -> None:
    """Server health, items by status and the last run of each job."""
    with api() as client:
        health = client.health()
    if emit(health):
        return
    detail(
        health["shop"],
        [
            ("server time", when(health["time"])),
            ("failed messages", health["failed_notifications"]),
        ],
    )
    table("Items", ["status", "#"], sorted(health["items"].items()))
    table(
        "Jobs",
        ["job", "status", "finished"],
        [(name, run["status"], when(run["finished_at"])) for name, run in health["jobs"].items()],
    )
