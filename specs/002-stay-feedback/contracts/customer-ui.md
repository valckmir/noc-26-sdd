# Customer UI Contract: Stay Feedback

Extends the "Manage reservation" flow from
[001 customer UI](../../001-cat-room-booking/contracts/customer-ui.md).

After a reservation is opened by its code:

- **Cancelled reservation**: no feedback section.
- **Active, departure date not reached** (facility-local date in
  `HOTEL_TIMEZONE`): no feedback form.
- **Active, departure date reached, no feedback yet**: show a "Rate your stay"
  form with a 1–5 rating (no preselected value) and a review text area limited to
  500 characters. On submit, show a thank-you message or the validation error.
- **Feedback already submitted**: show the submitted rating and review; offer no
  form to submit or change it.

No other customer's feedback and no staff listing is shown. No external
notification is sent.
