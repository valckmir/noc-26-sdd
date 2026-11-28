# Staff CLI Contract: Feedback Listing

Extends the staff Typer CLI from
[001 staff CLI](../../001-cat-room-booking/contracts/staff-cli.md).

```text
cathotel feedback list
```

- Prints one line per feedback, newest first:

  ```text
  2026-11-28  123-456  2026-11-20 to 2026-11-25  5/5  Great care, thank you!
  ```

  Columns: submission date, reservation code, stay dates, rating, review.
  Line breaks inside a review are printed as spaces.
- Prints `No feedback yet.` when nothing is stored.
- Uses the same Pydantic Settings, `.env`, and SQLite database as the customer
  application.
- The operating environment is responsible for allowing only staff to invoke the
  command.
