"""A thin client of the desk's HTTP API."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, datetime
from typing import Any

import httpx

DEFAULT_TIMEOUT = 10.0
ITEMS_PAGE = 200


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, detail: dict[str, Any]) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.detail = detail

    def __str__(self) -> str:
        return f"{self.message} ({self.status})"


def _iso(value: datetime | date | None) -> str | None:
    return None if value is None else value.isoformat()


def _clean(params: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in params.items() if v is not None and v != ""}


class ApiClient:
    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        *,
        http: httpx.Client | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self._http = http or httpx.Client(base_url=self.base_url, timeout=timeout)

    def close(self) -> None:
        self._http.close()

    # -- plumbing -----------------------------------------------------------

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        content: str | None = None,
        content_type: str | None = None,
    ) -> httpx.Response:
        headers = self._headers()
        if content_type:
            headers["Content-Type"] = content_type
        try:
            response = self._http.request(
                method,
                path,
                params=_clean(params or {}),
                json=json,
                content=content,
                headers=headers,
            )
        except httpx.TransportError as exc:
            raise ApiError(0, "unreachable", f"cannot reach the desk server: {exc}", {}) from exc
        if response.status_code >= 400:
            raise self._error(response)
        return response

    @staticmethod
    def _error(response: httpx.Response) -> ApiError:
        try:
            body = response.json()
        except ValueError:
            return ApiError(
                response.status_code, "http", response.text or response.reason_phrase, {}
            )
        if isinstance(body, dict) and "error" in body:
            return ApiError(
                response.status_code,
                str(body["error"]),
                str(body.get("message")),
                dict(body.get("detail") or {}),
            )
        detail = body.get("detail") if isinstance(body, dict) else body
        if isinstance(detail, list):
            message = "; ".join(
                f"{'.'.join(str(p) for p in d.get('loc', [])[1:])}: {d.get('msg')}" for d in detail
            )
        else:
            message = str(detail)
        return ApiError(response.status_code, "http", message, {})

    def get(self, path: str, **params: Any) -> Any:
        return self.request("GET", path, params=params).json()

    def post(self, path: str, body: Any = None, **params: Any) -> Any:
        response = self.request("POST", path, params=params, json=body)
        return None if response.status_code == 204 else response.json()

    def patch(self, path: str, body: Any) -> Any:
        return self.request("PATCH", path, json=body).json()

    def delete(self, path: str) -> None:
        self.request("DELETE", path)

    # -- auth ---------------------------------------------------------------

    def login(self, username: str, password: str, label: str = "") -> dict[str, Any]:
        body = self.post(
            "/auth/login", {"username": username, "password": password, "label": label}
        )
        self.token = body["token"]
        return dict(body)

    def logout(self) -> None:
        self.post("/auth/logout")
        self.token = None

    def me(self) -> dict[str, Any]:
        return dict(self.get("/auth/me"))

    def health(self) -> dict[str, Any]:
        return dict(self.get("/health"))

    # -- catalogue ----------------------------------------------------------

    def categories(self) -> list[dict[str, Any]]:
        return list(self.get("/categories"))

    def add_category(self, **fields: Any) -> dict[str, Any]:
        return dict(self.post("/categories", fields))

    def change_category(self, category_id: int, **fields: Any) -> dict[str, Any]:
        return dict(self.patch(f"/categories/{category_id}", fields))

    def items_page(
        self,
        *,
        q: str = "",
        category: str | None = None,
        status: str | None = None,
        include_retired: bool = False,
        sort: str = "serial",
        limit: int | None = None,
        offset: int = 0,
    ) -> dict[str, Any]:
        return dict(
            self.get(
                "/items",
                q=q,
                category=category,
                status=status,
                include_retired=include_retired or None,
                sort=sort,
                limit=limit,
                offset=offset,
            )
        )

    def iter_items(self, **filters: Any) -> Iterator[dict[str, Any]]:
        """Every item matching ``filters``, fetching as many pages as needed."""
        offset = 0
        while True:
            page = self.items_page(limit=ITEMS_PAGE, offset=offset, **filters)
            batch = page["items"]
            yield from batch
            offset += len(batch)
            if len(batch) < ITEMS_PAGE:
                break

    def item(self, item_id: int) -> dict[str, Any]:
        return dict(self.get(f"/items/{item_id}"))

    def item_by_serial(self, serial: str) -> dict[str, Any]:
        return dict(self.get(f"/items/by-serial/{serial}"))

    def add_item(self, **fields: Any) -> dict[str, Any]:
        return dict(self.post("/items", fields))

    def change_item(self, item_id: int, **fields: Any) -> dict[str, Any]:
        return dict(self.patch(f"/items/{item_id}", fields))

    def retire_item(self, item_id: int, reason: str) -> dict[str, Any]:
        return dict(self.post(f"/items/{item_id}/retire", {"reason": reason}))

    def calendar(self, item_id: int) -> list[dict[str, Any]]:
        return list(self.get(f"/items/{item_id}/calendar"))

    def quote(
        self, item_id: int, start: datetime, end: datetime, customer_id: int | None = None
    ) -> dict[str, Any]:
        return dict(
            self.get(
                f"/items/{item_id}/quote",
                start_at=_iso(start),
                end_at=_iso(end),
                customer_id=customer_id,
            )
        )

    def import_catalog(self, text: str, dry_run: bool = False) -> dict[str, Any]:
        response = self.request(
            "POST",
            "/imports/catalog",
            params={"dry-run": dry_run or None},
            content=text,
            content_type="text/csv",
        )
        return dict(response.json())

    # -- customers ----------------------------------------------------------

    def customers(
        self, q: str = "", blocked: bool | None = None, limit: int | None = None, offset: int = 0
    ) -> dict[str, Any]:
        return dict(self.get("/customers", q=q, blocked=blocked, limit=limit, offset=offset))

    def customer(self, customer_id: int) -> dict[str, Any]:
        return dict(self.get(f"/customers/{customer_id}"))

    def add_customer(self, **fields: Any) -> dict[str, Any]:
        return dict(self.post("/customers", fields))

    def change_customer(self, customer_id: int, **fields: Any) -> dict[str, Any]:
        return dict(self.patch(f"/customers/{customer_id}", fields))

    def verify_customer(self, customer_id: int) -> dict[str, Any]:
        return dict(self.post(f"/customers/{customer_id}/verify"))

    def block_customer(self, customer_id: int, blocked: bool, reason: str = "") -> dict[str, Any]:
        return dict(
            self.post(f"/customers/{customer_id}/block", {"blocked": blocked, "reason": reason})
        )

    def erase_customer(self, customer_id: int) -> None:
        self.delete(f"/customers/{customer_id}")

    def eligibility(self, customer_id: int) -> dict[str, Any]:
        return dict(self.get(f"/customers/{customer_id}/eligibility"))

    def customer_rentals(self, customer_id: int, status: str | None = None) -> list[Any]:
        return list(self.get(f"/customers/{customer_id}/rentals", status=status))

    # -- reservations -------------------------------------------------------

    def reservations(self, **filters: Any) -> dict[str, Any]:
        for key in ("from_at", "to_at"):
            if isinstance(filters.get(key), datetime):
                filters[key] = _iso(filters[key])
        return dict(self.get("/reservations", **filters))

    def reserve(
        self, customer_id: int, item_id: int, start: datetime, end: datetime, note: str = ""
    ) -> dict[str, Any]:
        return dict(
            self.post(
                "/reservations",
                {
                    "customer_id": customer_id,
                    "item_id": item_id,
                    "start_at": _iso(start),
                    "end_at": _iso(end),
                    "note": note,
                },
            )
        )

    def confirm(self, reservation_id: int) -> dict[str, Any]:
        return dict(self.post(f"/reservations/{reservation_id}/confirm"))

    def reschedule(self, reservation_id: int, start: datetime, end: datetime) -> dict[str, Any]:
        return dict(
            self.post(
                f"/reservations/{reservation_id}/reschedule",
                {"start_at": _iso(start), "end_at": _iso(end)},
            )
        )

    def cancel(self, reservation_id: int, reason: str = "") -> dict[str, Any]:
        return dict(self.post(f"/reservations/{reservation_id}/cancel", {"reason": reason}))

    def pickup(self, reservation_id: int, method: str = "card") -> dict[str, Any]:
        return dict(self.post(f"/reservations/{reservation_id}/pickup", {"method": method}))

    # -- rentals ------------------------------------------------------------

    def rentals(self, **filters: Any) -> dict[str, Any]:
        return dict(self.get("/rentals", **filters))

    def rental(self, rental_id: int) -> dict[str, Any]:
        return dict(self.get(f"/rentals/{rental_id}"))

    def checkout(
        self, customer_id: int, item_id: int, due: datetime, method: str = "card"
    ) -> dict[str, Any]:
        return dict(
            self.post(
                "/rentals",
                {
                    "customer_id": customer_id,
                    "item_id": item_id,
                    "due_at": _iso(due),
                    "method": method,
                },
            )
        )

    def return_rental(
        self,
        rental_id: int,
        condition: str = "good",
        damage_cents: int = 0,
        damage_note: str = "",
        refund_method: str = "cash",
    ) -> dict[str, Any]:
        return dict(
            self.post(
                f"/rentals/{rental_id}/return",
                {
                    "condition": condition,
                    "damage_cents": damage_cents,
                    "damage_note": damage_note,
                    "refund_method": refund_method,
                },
            )
        )

    def extend(self, rental_id: int, due: datetime, method: str = "card") -> dict[str, Any]:
        return dict(
            self.post(f"/rentals/{rental_id}/extend", {"due_at": _iso(due), "method": method})
        )

    def void(self, rental_id: int, reason: str) -> dict[str, Any]:
        return dict(self.post(f"/rentals/{rental_id}/void", {"reason": reason}))

    def bulk(self, operations: list[dict[str, Any]], stop_on_error: bool = False) -> dict[str, Any]:
        return dict(
            self.post("/rentals/bulk", {"operations": operations, "stop_on_error": stop_on_error})
        )

    def account(self, rental_id: int) -> dict[str, Any]:
        return dict(self.get(f"/rentals/{rental_id}/account"))

    def receipt(self, rental_id: int) -> str:
        return self.request("GET", f"/rentals/{rental_id}/receipt").text

    def pay(
        self, rental_id: int, kind: str, amount_cents: int, method: str, reference: str = ""
    ) -> dict[str, Any]:
        return dict(
            self.post(
                "/payments",
                {
                    "rental_id": rental_id,
                    "kind": kind,
                    "amount_cents": amount_cents,
                    "method": method,
                    "reference": reference,
                },
            )
        )

    def adjust(self, rental_id: int, amount_cents: int, reason: str) -> dict[str, Any]:
        return dict(
            self.post(
                "/payments/adjustments",
                {"rental_id": rental_id, "amount_cents": amount_cents, "reason": reason},
            )
        )

    # -- upkeep and reports ---------------------------------------------------

    def maintenance_open(self) -> list[Any]:
        return list(self.get("/maintenance"))

    def maintenance_due(self) -> list[Any]:
        return list(self.get("/maintenance/due"))

    def send_to_service(self, item_id: int, reason: str) -> dict[str, Any]:
        return dict(self.post(f"/items/{item_id}/service", {"reason": reason}))

    def service_done(
        self, record_id: int, notes: str = "", cost_cents: int = 0, condition: str = "good"
    ) -> dict[str, Any]:
        return dict(
            self.post(
                f"/maintenance/{record_id}/done",
                {"notes": notes, "cost_cents": cost_cents, "condition": condition},
            )
        )

    def notifications(self, limit: int = 50) -> list[Any]:
        return list(self.get("/notifications", limit=limit))

    def failed_notifications(self) -> list[Any]:
        return list(self.get("/notifications/failed"))

    def retry_notification(self, notification_id: int) -> dict[str, Any]:
        return dict(self.post(f"/notifications/{notification_id}/retry"))

    def daily(self, first: date | None = None, last: date | None = None) -> list[Any]:
        return list(self.get("/reports/daily", first=_iso(first), last=_iso(last)))

    def daily_csv(self, first: date, last: date) -> str:
        return self.request(
            "GET", "/reports/daily.csv", params={"first": _iso(first), "last": _iso(last)}
        ).text

    def overdue(self, limit: int = 100) -> list[Any]:
        return list(self.get("/reports/overdue", limit=limit))

    def fleet(self) -> dict[str, Any]:
        return dict(self.get("/reports/fleet"))

    def staff(self) -> list[Any]:
        return list(self.get("/staff"))

    def add_staff(self, **fields: Any) -> dict[str, Any]:
        return dict(self.post("/staff", fields))

    def change_staff(self, staff_id: int, **fields: Any) -> dict[str, Any]:
        return dict(self.patch(f"/staff/{staff_id}", fields))

    def audit(
        self, actor: str | None = None, action: str | None = None, limit: int = 100
    ) -> list[Any]:
        return list(self.get("/audit", actor=actor, action=action, limit=limit))
