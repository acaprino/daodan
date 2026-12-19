"""Staff accounts, categories, service, the outbox and the audit log."""

from __future__ import annotations

import typer

from shop_cli.output import emit, money, ok, table, when
from shop_cli.session import api
from shop_domain.money import parse_amount

app = typer.Typer(help="Manager tools.")
staff_app = typer.Typer(help="Staff accounts.")
category_app = typer.Typer(help="Equipment categories.")
service_app = typer.Typer(help="Items in service.")
outbox_app = typer.Typer(help="Messages to customers.")
app.add_typer(staff_app, name="staff")
app.add_typer(category_app, name="categories")
app.add_typer(service_app, name="service")
app.add_typer(outbox_app, name="outbox")


@staff_app.command("list")
def staff_list() -> None:
    with api() as client:
        members = client.staff()
    if emit(members):
        return
    table(
        "Staff",
        ["#", "user", "name", "role", "active"],
        [
            (m["id"], m["username"], m["display_name"], m["role"], "yes" if m["active"] else "no")
            for m in members
        ],
    )


@staff_app.command("add")
def staff_add(
    username: str,
    display_name: str,
    role: str = typer.Option("clerk"),
    password: str = typer.Option(..., prompt=True, hide_input=True, confirmation_prompt=True),
) -> None:
    with api() as client:
        member = client.add_staff(
            username=username, display_name=display_name, role=role, password=password
        )
    ok(f"{member['username']} added as {member['role']}")


@staff_app.command("role")
def staff_role(staff_id: int, role: str) -> None:
    with api() as client:
        member = client.change_staff(staff_id, role=role)
    ok(f"{member['username']} is now {member['role']}")


@staff_app.command("disable")
def staff_disable(staff_id: int) -> None:
    with api() as client:
        member = client.change_staff(staff_id, active=False)
    ok(f"{member['username']} can no longer sign in")


@category_app.command("list")
def categories_list() -> None:
    with api() as client:
        found = client.categories()
    if emit(found):
        return
    table(
        "Categories",
        ["#", "code", "name", "deposit", "late fee/h", "day cap", "service", "rate %"],
        [
            (
                c["id"],
                c["code"],
                c["name"],
                money(c["deposit_cents"]),
                money(c["hourly_late_cents"]),
                money(c["daily_late_cap_cents"]),
                c["service_every"] or "-",
                c["rate_multiplier_pct"],
            )
            for c in found
        ],
    )


@category_app.command("add")
def categories_add(
    code: str,
    name: str,
    deposit: str = typer.Option("0"),
    late_hourly: str = typer.Option("0", "--late-hourly"),
    late_cap: str = typer.Option("0", "--late-cap"),
    service_every: int = typer.Option(0, "--service-every"),
    rate_pct: int = typer.Option(100, "--rate-pct"),
) -> None:
    with api() as client:
        body = client.add_category(
            code=code,
            name=name,
            deposit_cents=parse_amount(deposit),
            hourly_late_cents=parse_amount(late_hourly),
            daily_late_cap_cents=parse_amount(late_cap),
            service_every=service_every,
            rate_multiplier_pct=rate_pct,
        )
    ok(f"category {body['code']} added")


@category_app.command("rate")
def categories_rate(category_id: int, rate_pct: int) -> None:
    with api() as client:
        body = client.change_category(category_id, rate_multiplier_pct=rate_pct)
    ok(f"{body['code']} prices are now {body['rate_multiplier_pct']}% of the item rates")


@service_app.command("list")
def service_list(due: bool = typer.Option(False, "--due", help="Items that need service.")) -> None:
    with api() as client:
        found = client.maintenance_due() if due else client.maintenance_open()
    if emit(found):
        return
    if due:
        table(
            "Due for service",
            ["#", "serial", "name", "rentals"],
            [(i["id"], i["serial"], i["name"], i["rentals_since_service"]) for i in found],
        )
    else:
        table(
            "In service",
            ["#", "item", "since", "reason"],
            [(m["id"], m["item_id"], when(m["opened_at"]), m["reason"]) for m in found],
        )


@service_app.command("start")
def service_start(item_id: int, reason: str = typer.Option(..., "--reason", "-r")) -> None:
    with api() as client:
        record = client.send_to_service(item_id, reason)
    ok(f"item #{item_id} in service (record #{record['id']})")


@service_app.command("done")
def service_done(
    record_id: int,
    notes: str = typer.Option(""),
    cost: str = typer.Option("0"),
    condition: str = typer.Option("good"),
) -> None:
    with api() as client:
        record = client.service_done(record_id, notes, parse_amount(cost), condition)
    ok(f"item #{record['item_id']} back in the catalogue")


@outbox_app.command("list")
def outbox_list(
    failed: bool = typer.Option(False, "--failed"),
    limit: int = typer.Option(30),
) -> None:
    with api() as client:
        found = client.failed_notifications() if failed else client.notifications(limit)
    if emit(found):
        return
    table(
        "Messages",
        ["#", "to", "subject", "queued", "sent", "tries"],
        [
            (
                n["id"],
                n["recipient"],
                n["subject"],
                when(n["created_at"]),
                when(n["sent_at"]),
                n["attempts"],
            )
            for n in found
        ],
    )


@outbox_app.command("retry")
def outbox_retry(notification_id: int) -> None:
    with api() as client:
        client.retry_notification(notification_id)
    ok(f"message #{notification_id} will be sent on the next run")


@app.command("audit")
def audit(
    actor: str | None = typer.Option(None),
    action: str | None = typer.Option(None),
    limit: int = typer.Option(50),
) -> None:
    with api() as client:
        entries = client.audit(actor, action, limit)
    if emit(entries):
        return
    table(
        "Audit",
        ["when", "who", "what", "on"],
        [
            (
                when(e["at"]),
                e["actor"],
                e["action"],
                f"{e['entity']} #{e['entity_id']}" if e["entity_id"] else e["entity"],
            )
            for e in entries
        ],
    )
