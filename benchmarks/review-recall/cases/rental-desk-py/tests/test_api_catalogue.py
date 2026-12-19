from datetime import date, timedelta

from conftest import auth


def test_add_and_find_items(http, people, catalogue) -> None:
    catalogue.category("kayaks", deposit_cents=10000)
    headers = auth(people.clerk_token)
    created = http.post(
        "/items",
        json={
            "serial": "ky 01",
            "name": "Sit-on-top kayak",
            "category": "kayaks",
            "daily_rate_cents": 3500,
        },
        headers=headers,
    )
    assert created.status_code == 201, created.text
    assert created.json()["serial"] == "KY-01"
    page = http.get("/items", params={"q": "kayak"}, headers=headers).json()
    assert page["total"] == 1
    by_serial = http.get("/items/by-serial/ky-01", headers=headers)
    assert by_serial.json()["name"] == "Sit-on-top kayak"


def test_duplicate_serial_is_a_conflict(http, people, catalogue) -> None:
    catalogue.item("BK-001")
    response = http.post(
        "/items",
        json={"serial": "BK-001", "name": "Another", "category": "bikes", "daily_rate_cents": 100},
        headers=auth(people.clerk_token),
    )
    assert response.status_code == 409


def test_page_size_default_and_offset(http, people, catalogue) -> None:
    for n in range(12):
        catalogue.item(f"BK-{n:03d}")
    headers = auth(people.clerk_token)
    first = http.get("/items", params={"limit": 5}, headers=headers).json()
    assert [i["serial"] for i in first["items"]] == [f"BK-{n:03d}" for n in range(5)]
    assert first["total"] == 12
    rest = http.get("/items", params={"limit": 5, "offset": 10}, headers=headers).json()
    assert len(rest["items"]) == 2


def test_price_change_goes_into_quotes(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=1000)
    headers = auth(people.manager_token)
    params = {
        "start_at": clock.now().isoformat(),
        "end_at": (clock.now() + timedelta(days=1)).isoformat(),
    }
    assert (
        http.get(f"/items/{item.id}/quote", params=params, headers=headers).json()["total_cents"]
        == 1000
    )
    http.patch(f"/items/{item.id}", json={"daily_rate_cents": 1400}, headers=headers)
    assert (
        http.get(f"/items/{item.id}/quote", params=params, headers=headers).json()["total_cents"]
        == 1400
    )


def test_category_multiplier(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=1000)
    category_id = catalogue.category()
    http.patch(
        f"/categories/{category_id}",
        json={"rate_multiplier_pct": 120},
        headers=auth(people.manager_token),
    )
    params = {
        "start_at": clock.now().isoformat(),
        "end_at": (clock.now() + timedelta(days=1)).isoformat(),
    }
    quote = http.get(
        f"/items/{item.id}/quote", params=params, headers=auth(people.clerk_token)
    ).json()
    assert quote["daily_rate_cents"] == 1200


def test_retire_cancels_future_bookings(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=2)
    reservation = http.post(
        "/reservations",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "start_at": start.isoformat(),
            "end_at": (start + timedelta(days=1)).isoformat(),
        },
        headers=auth(people.clerk_token),
    ).json()
    denied = http.post(
        f"/items/{item.id}/retire", json={"reason": "stolen"}, headers=auth(people.clerk_token)
    )
    assert denied.status_code == 403
    body = http.post(
        f"/items/{item.id}/retire", json={"reason": "stolen"}, headers=auth(people.manager_token)
    ).json()
    assert body["cancelled_reservations"] == [reservation["id"]]
    assert body["item"]["status"] == "retired"


def test_customer_register_and_eligibility(http, people) -> None:
    headers = auth(people.clerk_token)
    created = http.post(
        "/customers",
        json={
            "full_name": "Marco Verdi",
            "email": "Marco@Example.org",
            "birth_date": "1985-02-11",
            "id_document": "AX998877",
        },
        headers=headers,
    )
    assert created.status_code == 201, created.text
    customer = created.json()
    assert customer["email"] == "marco@example.org"
    check = http.get(f"/customers/{customer['id']}/eligibility", headers=headers).json()
    assert check["can_rent"] is False
    http.post(f"/customers/{customer['id']}/verify", headers=headers)
    check = http.get(f"/customers/{customer['id']}/eligibility", headers=headers).json()
    assert check == {
        "customer_id": customer["id"],
        "can_rent": True,
        "problems": [],
        "open_rentals": 0,
        "balance_cents": 0,
    }


def test_customer_needs_a_contact(http, people) -> None:
    response = http.post(
        "/customers", json={"full_name": "No Contact"}, headers=auth(people.clerk_token)
    )
    assert response.status_code == 400


def test_minors_cannot_rent(http, people, catalogue, clock) -> None:
    customer = catalogue.customer(born=date(2012, 1, 1))
    check = http.get(
        f"/customers/{customer.id}/eligibility", headers=auth(people.clerk_token)
    ).json()
    assert check["can_rent"] is False
    assert any("at least 18" in p for p in check["problems"])


def test_block_needs_manager(http, people, catalogue) -> None:
    customer = catalogue.customer()
    denied = http.post(
        f"/customers/{customer.id}/block",
        json={"blocked": True, "reason": "x"},
        headers=auth(people.clerk_token),
    )
    assert denied.status_code == 403
    done = http.post(
        f"/customers/{customer.id}/block",
        json={"blocked": True, "reason": "unpaid damage"},
        headers=auth(people.manager_token),
    )
    assert done.json()["blocked"] is True


def test_erase_keeps_accounts(http, people, catalogue) -> None:
    customer = catalogue.customer()
    assert (
        http.delete(f"/customers/{customer.id}", headers=auth(people.manager_token)).status_code
        == 204
    )
    shown = http.get(f"/customers/{customer.id}", headers=auth(people.clerk_token)).json()
    assert shown["erased"] is True
    assert shown["email"] is None
    page = http.get("/customers", headers=auth(people.clerk_token)).json()
    assert page["total"] == 0


def test_only_managers_change_prices(http, people, catalogue) -> None:
    item = catalogue.item(rate=1000)
    refused = http.patch(
        f"/items/{item.id}", json={"daily_rate_cents": 900}, headers=auth(people.clerk_token)
    )
    assert refused.status_code == 403
    renamed = http.patch(
        f"/items/{item.id}", json={"name": "Trekking bike"}, headers=auth(people.clerk_token)
    )
    assert renamed.status_code == 200
    assert renamed.json()["daily_rate_cents"] == 1000
