from datetime import timedelta

from conftest import auth


def book(http, token, customer_id, item_id, start, end):
    return http.post(
        "/reservations",
        json={
            "customer_id": customer_id,
            "item_id": item_id,
            "start_at": start.isoformat(),
            "end_at": end.isoformat(),
        },
        headers=auth(token),
    )


def test_booking_is_held_and_quoted(http, people, catalogue, clock, desk) -> None:
    item = catalogue.item(rate=1500)
    customer = catalogue.customer(tier="silver")
    start = clock.now() + timedelta(days=2)
    response = book(
        http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=2)
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "held"
    assert body["quote_cents"] == 2850
    assert body["hold_until"].startswith(
        (start + timedelta(hours=desk.settings.reservation_hold_hours)).date().isoformat()
    )


def test_overlapping_booking_is_refused(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    first = catalogue.customer()
    second = catalogue.customer("Anna Bianchi", "anna@example.org")
    start = clock.now() + timedelta(days=1)
    assert (
        book(
            http, people.clerk_token, first.id, item.id, start, start + timedelta(days=3)
        ).status_code
        == 201
    )
    clash = book(
        http,
        people.clerk_token,
        second.id,
        item.id,
        start + timedelta(days=1),
        start + timedelta(days=4),
    )
    assert clash.status_code == 409
    assert "reservation #" in clash.json()["message"]


def test_bookings_far_apart_both_succeed(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    assert (
        book(
            http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=1)
        ).status_code
        == 201
    )
    later = start + timedelta(days=5)
    assert (
        book(
            http, people.clerk_token, customer.id, item.id, later, later + timedelta(days=1)
        ).status_code
        == 201
    )
    calendar = http.get(f"/items/{item.id}/calendar", headers=auth(people.clerk_token)).json()
    assert len(calendar) == 2


def test_too_long_or_in_the_past(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    assert (
        book(
            http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=30)
        ).status_code
        == 400
    )
    assert (
        book(
            http,
            people.clerk_token,
            customer.id,
            item.id,
            clock.now() - timedelta(days=1),
            clock.now() + timedelta(days=1),
        ).status_code
        == 400
    )


def test_confirm_cancel_and_status_rules(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    reservation = book(
        http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=1)
    ).json()
    headers = auth(people.clerk_token)
    confirmed = http.post(f"/reservations/{reservation['id']}/confirm", headers=headers)
    assert confirmed.json()["status"] == "confirmed"
    again = http.post(f"/reservations/{reservation['id']}/confirm", headers=headers)
    assert again.status_code == 400
    cancelled = http.post(
        f"/reservations/{reservation['id']}/cancel",
        json={"reason": "customer called"},
        headers=headers,
    )
    assert cancelled.json()["status"] == "cancelled"


def test_pickup_turns_reservation_into_rental(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=1000)
    customer = catalogue.customer()
    start = clock.now() + timedelta(hours=1)
    reservation = book(
        http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=2)
    ).json()
    clock.set(start)
    response = http.post(
        f"/reservations/{reservation['id']}/pickup",
        json={"method": "cash"},
        headers=auth(people.clerk_token),
    )
    assert response.status_code == 201, response.text
    rental = response.json()["rental"]
    assert rental["reservation_id"] == reservation["id"]
    shown = http.get(f"/reservations/{reservation['id']}", headers=auth(people.clerk_token))
    assert shown.json()["status"] == "picked_up"


def test_reschedule_moves_and_requotes(http, people, catalogue, clock) -> None:
    item = catalogue.item(rate=1000)
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    reservation = book(
        http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=1)
    ).json()
    new_start = start + timedelta(days=3)
    moved = http.post(
        f"/reservations/{reservation['id']}/reschedule",
        json={
            "start_at": new_start.isoformat(),
            "end_at": (new_start + timedelta(days=3)).isoformat(),
        },
        headers=auth(people.clerk_token),
    )
    assert moved.status_code == 200
    assert moved.json()["quote_cents"] == 3000


def test_search_by_status(http, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    book(http, people.clerk_token, customer.id, item.id, start, start + timedelta(days=1))
    page = http.get(
        "/reservations", params={"status": "held"}, headers=auth(people.clerk_token)
    ).json()
    assert page["total"] == 1
    bad = http.get("/reservations", params={"status": "lost"}, headers=auth(people.clerk_token))
    assert bad.status_code == 400
