# Implementation Plan: Customer Stay Feedback

**Branch**: `002-stay-feedback` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-stay-feedback/spec.md`

## Summary

Let customers rate (1–5) and review (≤500 characters) a finished stay from the
existing "Manage reservation" page, using only the reservation code. Feedback is
stored in a new `Feedback` SQLite table with at most one row per reservation.
Staff read all feedback with a new `cathotel feedback list` command in the
existing Typer CLI. Eligibility and validation rules live in a new feedback
service; the Streamlit view and Typer command remain thin adapters.

## Technical Context

**Language/Version**: Python 3.13 (from `pyproject.toml`)

**Primary Dependencies**: Streamlit, Typer, SQLModel, Pydantic Settings (no new dependencies)

**Storage**: SQLite, new `feedback` table created by the existing `create_db_and_tables`

**Testing**: pytest; service unit tests, Typer CLI integration test, Streamlit AppTest acceptance test

**Target Platform**: Python 3.13 environment; local/single-facility deployment

**Project Type**: Single Python web application with a staff CLI

**Performance Goals**: No explicit performance target is defined for this feature.

**Constraints**: Feedback rules (eligibility, rating range, review length, one
per reservation) MUST live in a service. Eligibility uses the facility-local date
from `HOTEL_TIMEZONE`. Existing SQLite databases MUST keep working without a
migration step. The customer UI MUST NOT expose the staff feedback listing.

**Scale/Scope**: One feedback per reservation; no editing, replies, analytics, or
public display of reviews.

## Constitution Check

- **Customer-centered simplicity**: Pass. One short form (rating + review) on the
  page customers already use for their reservation; staff get one read-only
  command that makes the collected feedback useful.
- **Layered business logic**: Pass. Eligibility, validation, and uniqueness rules
  are in `services/feedback.py`; `web.py` and `cli.py` only collect input and
  display results.
- **Simplicity over complexity**: Pass. One new table, one service module, one
  CLI command; no new dependencies, no migrations framework, no feedback editing.
- **Role-aware experiences**: Pass. Customers can submit and see only the feedback
  of the reservation they hold the code for; listing all feedback is staff-only
  via the CLI.
- **Intentional code comments**: Pass. Comments only where a decision is not
  obvious from code.

Post-design re-check: no violations.

## Project Structure

### Documentation (this feature)

```text
specs/002-stay-feedback/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── customer-ui.md
│   └── staff-cli.md
└── tasks.md
```

### Source Code (repository root)

```text
src/cathotel/
├── models.py              # + Feedback SQLModel
├── services/
│   └── feedback.py        # new: eligibility, validation, submit, list
├── web.py                 # + feedback section in "Manage reservation"
└── cli.py                 # + `feedback list` command

tests/
├── unit/test_feedback_service.py
├── integration/test_feedback_cli.py
└── acceptance/test_customer_feedback.py
```

**Structure Decision**: Extend the existing `src/cathotel` package following the
pattern of feature 001: one focused service module next to `capacity.py` and
`reservations.py`, with views and commands as adapters.

## Complexity Tracking

No constitution violations or unjustified architectural complexity.
