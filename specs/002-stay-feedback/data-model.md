# Data Model: Customer Stay Feedback

## Feedback

One customer's feedback on one reservation's stay.

| Field | Type | Rules |
|---|---|---|
| id | integer | Internal generated identity |
| reservation_id | integer | Required; references `Reservation.id`; unique |
| rating | integer | Required; whole number 1–5 |
| review | string | Required; trimmed; 1–500 characters |
| created_at | datetime | Required; submission instant |

## Relationships and invariants

- A `Reservation` has zero or one `Feedback`; `Feedback.reservation_id` is
  unique, so a second submission is rejected by storage as well as the service.
- Feedback can be created only when the reservation is `active` and its
  `departure_date` is on or before the facility-local date in `HOTEL_TIMEZONE`.
- Feedback is never updated or deleted by the application.

The existing `Reservation` and `CapacityDate` models are unchanged
(see [001 data model](../001-cat-room-booking/data-model.md)).
