from datetime import timedelta

from conftest import auth


def test_login_and_me(http, people) -> None:
    response = http.post("/auth/login", json={"username": "luca", "password": "clerk-pw-1"})
    assert response.status_code == 200
    token = response.json()["token"]
    me = http.get("/auth/me", headers=auth(token)).json()
    assert me["role"] == "clerk"
    assert http.post("/auth/logout", headers=auth(token)).status_code == 204
    assert http.get("/auth/me", headers=auth(token)).status_code == 401


def test_wrong_password(http, people) -> None:
    response = http.post("/auth/login", json={"username": "luca", "password": "nope-nope"})
    assert response.status_code == 401


def test_requests_without_token_are_refused(http, people) -> None:
    assert http.get("/items").status_code == 401
    assert http.get("/items", headers={"Authorization": "Basic abc"}).status_code == 401


def test_clerk_cannot_change_categories(http, people, catalogue) -> None:
    category_id = catalogue.category()
    response = http.patch(
        f"/categories/{category_id}",
        json={"name": "Bicycles"},
        headers=auth(people.clerk_token),
    )
    assert response.status_code == 403


def test_checkout_takes_price_and_deposit(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=2000)
    customer = catalogue.customer()
    due = clock.now() + timedelta(days=2)
    response = http.post(
        "/rentals",
        json={"customer_id": customer.id, "item_id": item.id, "due_at": due.isoformat()},
        headers=auth(people.clerk_token),
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["quote"]["total_cents"] == 4000
    assert body["deposit_cents"] == 5000
    rental_id = body["rental"]["id"]
    account = http.get(f"/rentals/{rental_id}/account", headers=auth(people.clerk_token)).json()
    assert account["balance_cents"] == 0
    assert account["deposit_held_cents"] == 5000
    assert http.get(f"/items/{item.id}", headers=auth(people.clerk_token)).json()["status"] == "out"


def test_item_that_is_out_cannot_go_out_again(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    first = catalogue.customer()
    second = catalogue.customer("Paolo Neri", "paolo@example.org")
    due = (clock.now() + timedelta(days=1)).isoformat()
    headers = auth(people.clerk_token)
    ok = http.post(
        "/rentals",
        json={"customer_id": first.id, "item_id": item.id, "due_at": due},
        headers=headers,
    )
    assert ok.status_code == 201
    again = http.post(
        "/rentals",
        json={"customer_id": second.id, "item_id": item.id, "due_at": due},
        headers=headers,
    )
    assert again.status_code == 409
    assert again.json()["error"] == "unavailable"


def test_unverified_customer_cannot_rent(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer(verified=False)
    response = http.post(
        "/rentals",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "due_at": (clock.now() + timedelta(days=1)).isoformat(),
        },
        headers=auth(people.clerk_token),
    )
    assert response.status_code == 409
    assert "identity" in response.json()["message"]


def test_open_rental_limit(http, people, catalogue, clock, desk) -> None:
    customer = catalogue.customer()
    due = (clock.now() + timedelta(days=1)).isoformat()
    headers = auth(people.clerk_token)
    for n in range(desk.settings.max_open_rentals):
        item = catalogue.item(serial=f"BK-10{n}")
        response = http.post(
            "/rentals",
            json={"customer_id": customer.id, "item_id": item.id, "due_at": due},
            headers=headers,
        )
        assert response.status_code == 201
    extra = catalogue.item(serial="BK-199")
    response = http.post(
        "/rentals",
        json={"customer_id": customer.id, "item_id": extra.id, "due_at": due},
        headers=headers,
    )
    assert response.status_code == 409


def test_return_late_with_damage_closes_and_charges(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    headers = auth(people.clerk_token)
    due = clock.now() + timedelta(days=1)
    rental = http.post(
        "/rentals",
        json={"customer_id": customer.id, "item_id": item.id, "due_at": due.isoformat()},
        headers=headers,
    ).json()["rental"]
    clock.set(due + timedelta(hours=3))
    response = http.post(
        f"/rentals/{rental['id']}/return",
        json={"condition": "worn", "damage_cents": 1500, "damage_note": "bent mudguard"},
        headers=headers,
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["late_hours"] == 3
    assert body["late_fee_cents"] == 900
    assert body["damage_cents"] == 1500
    assert body["rental"]["status"] == "returned"
    shown = http.get(f"/items/{item.id}", headers=headers).json()
    assert shown["status"] == "available"
    assert shown["condition"] == "worn"
    assert shown["rentals_since_service"] == 1


def test_damaged_return_sends_item_to_service(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    headers = auth(people.clerk_token)
    rental = http.post(
        "/rentals",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "due_at": (clock.now() + timedelta(hours=5)).isoformat(),
        },
        headers=headers,
    ).json()["rental"]
    body = http.post(
        f"/rentals/{rental['id']}/return",
        json={"condition": "damaged", "damage_cents": 0, "damage_note": "chain snapped"},
        headers=headers,
    ).json()
    assert body["sent_to_service"] is True
    assert http.get(f"/items/{item.id}", headers=headers).json()["status"] == "maintenance"
    records = http.get("/maintenance", headers=headers).json()
    assert [r["item_id"] for r in records] == [item.id]


def test_extend_charges_the_difference(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=1000)
    customer = catalogue.customer()
    headers = auth(people.clerk_token)
    rental = http.post(
        "/rentals",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "due_at": (clock.now() + timedelta(days=1)).isoformat(),
        },
        headers=headers,
    ).json()["rental"]
    new_due = clock.now() + timedelta(days=3)
    extended = http.post(
        f"/rentals/{rental['id']}/extend", json={"due_at": new_due.isoformat()}, headers=headers
    )
    assert extended.status_code == 200
    assert extended.json()["quote_cents"] == 3000
    payments = http.get(f"/rentals/{rental['id']}/account", headers=headers).json()["payments"]
    assert [p["amount_cents"] for p in payments if p["kind"] == "rental"] == [1000, 2000]


def test_manager_voids_and_everything_is_given_back(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    rental = http.post(
        "/rentals",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "due_at": (clock.now() + timedelta(days=1)).isoformat(),
        },
        headers=auth(people.clerk_token),
    ).json()["rental"]
    clerk_try = http.post(
        f"/rentals/{rental['id']}/void", json={"reason": "typo"}, headers=auth(people.clerk_token)
    )
    assert clerk_try.status_code == 403
    voided = http.post(
        f"/rentals/{rental['id']}/void",
        json={"reason": "wrong customer"},
        headers=auth(people.manager_token),
    )
    assert voided.status_code == 200
    assert voided.json()["status"] == "void"
    account = http.get(
        f"/rentals/{rental['id']}/account", headers=auth(people.manager_token)
    ).json()
    assert sum(p["amount_cents"] for p in account["payments"]) == 0


def test_bulk_extend_reports_each_operation(http, people, catalogue, clock) -> None:
    customer = catalogue.customer()
    headers = auth(people.manager_token)
    ids = []
    for n in range(2):
        item = catalogue.item(serial=f"BK-20{n}")
        ids.append(
            http.post(
                "/rentals",
                json={
                    "customer_id": customer.id,
                    "item_id": item.id,
                    "due_at": (clock.now() + timedelta(days=1)).isoformat(),
                },
                headers=headers,
            ).json()["rental"]["id"]
        )
    later = (clock.now() + timedelta(days=2)).isoformat()
    body = http.post(
        "/rentals/bulk",
        json={
            "operations": [
                {"rental_id": ids[0], "action": "extend", "due_at": later},
                {"rental_id": 999, "action": "extend", "due_at": later},
                {"rental_id": ids[1], "action": "void", "reason": "duplicate entry"},
            ]
        },
        headers=headers,
    ).json()
    assert [r["ok"] for r in body["results"]] == [True, False, True]
    assert body["succeeded"] == 2


def test_receipt_lists_payments(http, people, catalogue, clock) -> None:
    item = catalogue.item(name="City bike")
    customer = catalogue.customer()
    headers = auth(people.clerk_token)
    rental = http.post(
        "/rentals",
        json={
            "customer_id": customer.id,
            "item_id": item.id,
            "due_at": (clock.now() + timedelta(days=1)).isoformat(),
        },
        headers=headers,
    ).json()["rental"]
    text = http.get(f"/rentals/{rental['id']}/receipt", headers=headers).text
    assert "City bike (BK-001)" in text
    assert "Deposit taken (card)" in text
    assert "€70.00" in text
