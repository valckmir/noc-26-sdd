# Research: Customer Stay Feedback

## Decision: Store feedback in a separate table

**Decision**: Add a `Feedback` table linked to `Reservation` by a unique
`reservation_id`, instead of adding feedback columns to `Reservation`.

**Rationale**: `SQLModel.metadata.create_all` creates missing tables but does not
add columns to existing ones. A new table therefore works with databases created
by feature 001 without any migration. The unique foreign key enforces "at most
one feedback per reservation" in storage.

**Alternatives considered**: Nullable feedback columns on `Reservation` (requires
a schema migration for existing databases); a migrations tool such as Alembic
(unnecessary complexity for one additive table).

## Decision: Reach feedback through reservation lookup

**Decision**: Show the feedback form in the existing "Manage reservation" flow
after a customer opens a reservation by its code.

**Rationale**: The reservation code is already the sole customer credential;
reusing the lookup avoids a new page and a second code-entry step.

**Alternatives considered**: A separate "Leave feedback" page with its own code
entry, which duplicates the lookup.

## Decision: Eligibility from the departure date in the facility timezone

**Decision**: Feedback is accepted for non-cancelled reservations when
`departure_date <= facility_today(HOTEL_TIMEZONE)`, reusing the existing
`services/dates.py` helper.

**Rationale**: Feedback is about services received, which is known only once the
stay ends. Reusing the facility-local date keeps rules consistent with booking
and cancellation.

**Alternatives considered**: Allowing feedback from check-in or at any time
(clarified against).

## Decision: Staff listing as a Typer command

**Decision**: Add `cathotel feedback list`, printing one line per feedback,
newest first.

**Rationale**: The CLI is the existing staff access path; a plain listing is the
simplest way for staff to read feedback.

**Alternatives considered**: CSV export or a staff web page; neither was
requested and the latter would break the customer-only web UI rule.
