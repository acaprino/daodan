"""Request and response bodies of the API."""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from shop_store import records

Condition = Literal["new", "good", "worn", "damaged"]
Method = Literal["cash", "card", "transfer"]


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---- auth -----------------------------------------------------------------


class LoginIn(Body):
    username: str
    password: str
    label: str = ""


class LoginOut(BaseModel):
    token: str
    expires_at: datetime
    username: str
    role: str


# ---- catalogue ------------------------------------------------------------


class CategoryIn(Body):
    code: str = Field(min_length=2, max_length=24, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1)
    deposit_cents: int = Field(default=0, ge=0)
    hourly_late_cents: int = Field(default=0, ge=0)
    daily_late_cap_cents: int = Field(default=0, ge=0)
    service_every: int = Field(default=0, ge=0)
    rate_multiplier_pct: int = Field(default=100, gt=0, le=1000)


class CategoryPatch(Body):
    name: str | None = None
    deposit_cents: int | None = Field(default=None, ge=0)
    hourly_late_cents: int | None = Field(default=None, ge=0)
    daily_late_cap_cents: int | None = Field(default=None, ge=0)
    service_every: int | None = Field(default=None, ge=0)
    rate_multiplier_pct: int | None = Field(default=None, gt=0, le=1000)


class CategoryOut(BaseModel):
    id: int
    code: str
    name: str
    deposit_cents: int
    hourly_late_cents: int
    daily_late_cap_cents: int
    service_every: int
    rate_multiplier_pct: int

    @classmethod
    def of(cls, c: records.Category) -> CategoryOut:
        return cls(**c.__dict__)


class ItemIn(Body):
    serial: str
    name: str
    category: str
    daily_rate_cents: int = Field(gt=0)
    deposit_cents: int | None = Field(default=None, ge=0)
    condition: Condition = "good"
    notes: str = ""


class ItemPatch(Body):
    name: str | None = None
    category: str | None = None
    daily_rate_cents: int | None = Field(default=None, gt=0)
    deposit_cents: int | None = Field(default=None, ge=0)
    condition: Condition | None = None
    notes: str | None = None


class ItemOut(BaseModel):
    id: int
    serial: str
    name: str
    category_id: int
    daily_rate_cents: int
    deposit_cents: int | None
    status: str
    condition: str
    rentals_since_service: int
    notes: str

    @classmethod
    def of(cls, i: records.Item) -> ItemOut:
        return cls(
            id=i.id,
            serial=i.serial,
            name=i.name,
            category_id=i.category_id,
            daily_rate_cents=i.daily_rate_cents,
            deposit_cents=i.deposit_cents,
            status=i.status,
            condition=i.condition,
            rentals_since_service=i.rentals_since_service,
            notes=i.notes,
        )


class ItemPage(BaseModel):
    items: list[ItemOut]
    total: int
    limit: int
    offset: int


class RetireIn(Body):
    reason: str = Field(min_length=3)


class RetireOut(BaseModel):
    item: ItemOut
    cancelled_reservations: list[int]


class SlotOut(BaseModel):
    start_at: datetime
    end_at: datetime
    kind: str
    ref: int


class QuoteOut(BaseModel):
    days: int
    daily_rate_cents: int
    base_cents: int
    discount_pct: int
    discount_cents: int
    total_cents: int


# ---- customers ------------------------------------------------------------


class CustomerIn(Body):
    full_name: str = Field(min_length=2)
    email: str | None = None
    phone: str | None = None
    birth_date: date | None = None
    id_document: str | None = None
    tier: Literal["standard", "silver", "gold"] = "standard"
    marketing_ok: bool = False


class CustomerPatch(Body):
    full_name: str | None = Field(default=None, min_length=2)
    email: str | None = None
    phone: str | None = None
    birth_date: date | None = None
    id_document: str | None = None
    tier: Literal["standard", "silver", "gold"] | None = None
    marketing_ok: bool | None = None


class CustomerOut(BaseModel):
    id: int
    full_name: str
    email: str | None
    phone: str | None
    birth_date: date | None
    id_document: str | None
    id_verified: bool
    tier: str
    blocked: bool
    blocked_reason: str
    marketing_ok: bool
    erased: bool

    @classmethod
    def of(cls, c: records.Customer) -> CustomerOut:
        return cls(
            id=c.id,
            full_name=c.full_name,
            email=c.email,
            phone=c.phone,
            birth_date=c.birth_date,
            id_document=c.id_document,
            id_verified=c.id_verified,
            tier=c.tier,
            blocked=c.blocked,
            blocked_reason=c.blocked_reason,
            marketing_ok=c.marketing_ok,
            erased=c.erased,
        )


class CustomerPage(BaseModel):
    customers: list[CustomerOut]
    total: int
    limit: int
    offset: int


class BlockIn(Body):
    blocked: bool
    reason: str = ""


class EligibilityOut(BaseModel):
    customer_id: int
    can_rent: bool
    problems: list[str]
    open_rentals: int
    balance_cents: int


# ---- reservations ---------------------------------------------------------


class ReservationIn(Body):
    customer_id: int
    item_id: int
    start_at: AwareDatetime
    end_at: AwareDatetime
    note: str = ""


class RescheduleIn(Body):
    start_at: AwareDatetime
    end_at: AwareDatetime


class CancelIn(Body):
    reason: str = ""


class ReservationOut(BaseModel):
    id: int
    customer_id: int
    item_id: int
    start_at: datetime
    end_at: datetime
    status: str
    hold_until: datetime
    quote_cents: int
    source: str
    note: str

    @classmethod
    def of(cls, r: records.Reservation) -> ReservationOut:
        return cls(
            id=r.id,
            customer_id=r.customer_id,
            item_id=r.item_id,
            start_at=r.start_at,
            end_at=r.end_at,
            status=r.status,
            hold_until=r.hold_until,
            quote_cents=r.quote_cents,
            source=r.source,
            note=r.note,
        )


class ReservationPage(BaseModel):
    reservations: list[ReservationOut]
    total: int
    limit: int
    offset: int


class PickupIn(Body):
    method: Method = "card"


# ---- rentals --------------------------------------------------------------


class CheckoutIn(Body):
    customer_id: int
    item_id: int
    due_at: AwareDatetime
    method: Method = "card"


class ExtendIn(Body):
    due_at: AwareDatetime
    method: Method = "card"


class VoidIn(Body):
    reason: str = Field(min_length=3)


class RentalOut(BaseModel):
    id: int
    customer_id: int
    item_id: int
    reservation_id: int | None
    start_at: datetime
    due_at: datetime
    returned_at: datetime | None
    status: str
    rate_cents: int
    quote_cents: int
    deposit_cents: int
    late_fee_cents: int
    damage_cents: int
    condition_out: str
    condition_in: str | None

    @classmethod
    def of(cls, r: records.Rental) -> RentalOut:
        return cls(
            id=r.id,
            customer_id=r.customer_id,
            item_id=r.item_id,
            reservation_id=r.reservation_id,
            start_at=r.start_at,
            due_at=r.due_at,
            returned_at=r.returned_at,
            status=r.status,
            rate_cents=r.rate_cents,
            quote_cents=r.quote_cents,
            deposit_cents=r.deposit_cents,
            late_fee_cents=r.late_fee_cents,
            damage_cents=r.damage_cents,
            condition_out=r.condition_out,
            condition_in=r.condition_in,
        )


class RentalPage(BaseModel):
    rentals: list[RentalOut]
    total: int
    limit: int
    offset: int


class CheckoutOut(BaseModel):
    rental: RentalOut
    quote: QuoteOut
    deposit_cents: int


class ReturnIn(Body):
    condition: Condition = "good"
    damage_cents: int = Field(default=0, ge=0)
    damage_note: str = ""
    refund_method: Method = "cash"


class ReturnOut(BaseModel):
    rental: RentalOut
    late_hours: int
    late_fee_cents: int
    damage_cents: int
    deposit_kept_cents: int
    deposit_refund_cents: int
    outstanding_cents: int
    sent_to_service: bool


class BulkOp(Body):
    rental_id: int
    action: Literal["extend", "void"]
    due_at: AwareDatetime | None = None
    reason: str = ""


class BulkIn(Body):
    operations: list[BulkOp] = Field(min_length=1, max_length=100)
    stop_on_error: bool = False


class BulkResult(BaseModel):
    rental_id: int
    action: str
    ok: bool
    message: str = ""


class BulkOut(BaseModel):
    results: list[BulkResult]
    succeeded: int
    failed: int


# ---- payments -------------------------------------------------------------


class PaymentIn(Body):
    rental_id: int
    kind: Literal["late_fee", "damage", "rental"]
    amount_cents: int = Field(gt=0)
    method: Method
    reference: str = ""


class AdjustmentIn(Body):
    rental_id: int
    amount_cents: int
    reason: str = Field(min_length=3)


class PaymentOut(BaseModel):
    id: int
    rental_id: int | None
    customer_id: int
    kind: str
    amount_cents: int
    method: str
    reference: str
    created_at: datetime

    @classmethod
    def of(cls, p: records.Payment) -> PaymentOut:
        return cls(
            id=p.id,
            rental_id=p.rental_id,
            customer_id=p.customer_id,
            kind=p.kind,
            amount_cents=p.amount_cents,
            method=p.method,
            reference=p.reference,
            created_at=p.created_at,
        )


class AccountOut(BaseModel):
    rental_id: int
    charged_cents: int
    paid_cents: int
    deposit_held_cents: int
    balance_cents: int
    payments: list[PaymentOut]


# ---- maintenance ----------------------------------------------------------


class ServiceIn(Body):
    reason: str = Field(min_length=3)


class ServiceDoneIn(Body):
    notes: str = ""
    cost_cents: int = Field(default=0, ge=0)
    condition: Condition = "good"


class MaintenanceOut(BaseModel):
    id: int
    item_id: int
    reason: str
    opened_at: datetime
    closed_at: datetime | None
    notes: str
    cost_cents: int

    @classmethod
    def of(cls, m: records.MaintenanceRecord) -> MaintenanceOut:
        return cls(
            id=m.id,
            item_id=m.item_id,
            reason=m.reason,
            opened_at=m.opened_at,
            closed_at=m.closed_at,
            notes=m.notes,
            cost_cents=m.cost_cents,
        )


# ---- notifications --------------------------------------------------------


class NotificationOut(BaseModel):
    id: int
    customer_id: int | None
    kind: str
    recipient: str
    subject: str
    created_at: datetime
    send_after: datetime
    sent_at: datetime | None
    attempts: int
    last_error: str

    @classmethod
    def of(cls, n: records.Notification) -> NotificationOut:
        return cls(
            id=n.id,
            customer_id=n.customer_id,
            kind=n.kind,
            recipient=n.recipient,
            subject=n.subject,
            created_at=n.created_at,
            send_after=n.send_after,
            sent_at=n.sent_at,
            attempts=n.attempts,
            last_error=n.last_error,
        )


# ---- reports, staff, audit -------------------------------------------------


class DayOut(BaseModel):
    day: date
    rentals_cents: int
    late_fees_cents: int
    damage_cents: int
    refunds_cents: int
    net_cents: int
    checkouts: int
    returns: int
    live: bool


class StaffIn(Body):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9._-]+$")
    display_name: str = Field(min_length=1)
    role: Literal["clerk", "manager"]
    password: str = Field(min_length=8)


class StaffPatch(Body):
    role: Literal["clerk", "manager"] | None = None
    password: str | None = Field(default=None, min_length=8)
    active: bool | None = None


class StaffOut(BaseModel):
    id: int
    username: str
    display_name: str
    role: str
    active: bool

    @classmethod
    def of(cls, s: records.Staff) -> StaffOut:
        return cls(
            id=s.id,
            username=s.username,
            display_name=s.display_name,
            role=s.role,
            active=s.active,
        )


class AuditOut(BaseModel):
    id: int
    at: datetime
    actor: str
    action: str
    entity: str
    entity_id: int | None
    detail: dict[str, object]


class ImportRowError(BaseModel):
    line: int
    message: str


class ImportOut(BaseModel):
    created: int
    updated: int
    skipped: int
    errors: list[ImportRowError]
