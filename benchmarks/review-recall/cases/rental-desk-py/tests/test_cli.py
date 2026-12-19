import json
from datetime import timedelta

from typer.testing import CliRunner

from shop_cli.main import app

runner = CliRunner()


def run(*args: str):
    result = runner.invoke(app, list(args), catch_exceptions=False)
    return result


def test_items_list_and_show(cli_client, catalogue) -> None:
    catalogue.item("BK-001", name="City bike")
    catalogue.item("BK-002", name="Cargo bike")
    result = run("items", "list", "bike")
    assert result.exit_code == 0, result.output
    assert "City bike" in result.output and "Cargo bike" in result.output
    shown = run("--json", "items", "show", "BK-002")
    assert json.loads(shown.output)["item"]["name"] == "Cargo bike"


def test_items_list_all_in_json(cli_client, catalogue) -> None:
    for n in range(30):
        catalogue.item(f"BK-{n:03d}")
    result = run("--json", "items", "list", "--all")
    assert len(json.loads(result.output)) == 30


def test_customer_add_and_find(cli_client) -> None:
    result = run(
        "customers",
        "add",
        "Sara Galli",
        "--email",
        "sara@example.org",
        "--born",
        "1992-07-15",
        "--document",
        "CB7766554",
    )
    assert result.exit_code == 0, result.output
    found = run("--json", "customers", "find", "sara")
    page = json.loads(found.output)
    assert page["total"] == 1
    assert page["customers"][0]["id_verified"] is False


def test_rental_out_and_list(cli_client, catalogue, clock) -> None:
    catalogue.item("BK-001")
    customer = catalogue.customer()
    due = (clock.now() + timedelta(days=2)).isoformat()
    result = run("rentals", "out", str(customer.id), "BK-001", "--due", due)
    assert result.exit_code == 0, result.output
    assert "rental #1 out" in result.output
    listed = run("--json", "rentals", "list")
    assert json.loads(listed.output)["total"] == 1


def test_errors_become_messages(cli_client, catalogue) -> None:
    catalogue.item("BK-001")
    customer = catalogue.customer(verified=False)
    result = runner.invoke(app, ["rentals", "out", str(customer.id), "BK-001", "--due", "+1d"])
    assert result.exit_code == 2
    assert "identity document" in result.output


def test_booking_from_the_cli(cli_client, catalogue, clock) -> None:
    item = catalogue.item("BK-001")
    customer = catalogue.customer()
    start = (clock.now() + timedelta(days=2)).isoformat()
    end = (clock.now() + timedelta(days=3)).isoformat()
    result = run("book", "new", str(customer.id), str(item.id), "--from", start, "--to", end)
    assert result.exit_code == 0, result.output
    assert "reservation #1 held" in result.output


def test_status_and_whoami(cli_client) -> None:
    assert "marta" in run("whoami").output
    assert run("status").exit_code == 0


def test_bulk_file(cli_client, catalogue, clock, tmp_path) -> None:
    catalogue.item("BK-001")
    customer = catalogue.customer()
    due = (clock.now() + timedelta(days=1)).isoformat()
    run("rentals", "out", str(customer.id), "BK-001", "--due", due)
    ops = tmp_path / "ops.json"
    ops.write_text(json.dumps([{"rental_id": 1, "action": "void", "reason": "test entry"}]))
    result = run("rentals", "bulk", str(ops))
    assert result.exit_code == 0, result.output
    assert "1 done, 0 refused" in result.output
