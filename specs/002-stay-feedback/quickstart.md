# Quickstart: Customer Stay Feedback

Prerequisites and setup are the same as in
[001 quickstart](../001-cat-room-booking/quickstart.md).

## Leave feedback as a customer

```sh
uv run streamlit run src/cathotel/web.py
```

Open "Manage reservation", enter the code of an active reservation whose
departure date has arrived, choose a rating, write a review, and submit.

Expected result: a thank-you message; reopening the reservation shows the
submitted feedback without a form. Reservations before departure or cancelled
reservations show no form.

## Read feedback as staff

```sh
uv run cathotel feedback list
```

Expected result: one line per feedback as described in
[staff-cli.md](contracts/staff-cli.md), or `No feedback yet.`

## Validate

```sh
uv run pytest
```

Coverage should demonstrate eligibility (departure date reached, not cancelled),
rating and review validation, one feedback per reservation, the customer form
flow, and the staff listing.
