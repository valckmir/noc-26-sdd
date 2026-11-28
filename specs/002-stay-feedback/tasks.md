# Tasks: Customer Stay Feedback

**Input**: Design documents from `/specs/002-stay-feedback/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, and `contracts/`

**Organization**: Tasks are grouped by user story: customer feedback submission (P1), then staff feedback listing (P2). Tests are included, following the validation approach of feature 001.

## Phase 1: Foundational (Blocking Prerequisites)

**Purpose**: Provide the feedback storage model used by both stories. No setup is needed; the project and dependencies already exist.

- [ ] T001 Define the `Feedback` SQLModel in `src/cathotel/models.py` with a unique `reservation_id` foreign key to `reservation.id`, `rating` constrained to 1–5, `review` constrained to 1–500 characters, and a UTC `created_at` timestamp, per `data-model.md`.

**Checkpoint**: `create_db_and_tables` creates the `feedback` table in new and existing databases.

---

## Phase 2: User Story 1 - Leave Feedback for a Stay (Priority: P1) 🎯 MVP

**Goal**: Customers who open an active reservation whose departure date has arrived can submit one rating and review; ineligible reservations get no form.

**Independent Test**: With an active reservation whose departure date is today, open it by code, submit a rating and review, and verify the feedback is stored and shown on reopening without a form.

### Tests for User Story 1

- [ ] T002 [P] [US1] Add feedback-service tests for eligibility (departure date today/past/future in `HOTEL_TIMEZONE`, cancelled reservation), rating range 1–5, trimmed required review up to 500 characters, unknown code, and refusal of a second submission in `tests/unit/test_feedback_service.py`.
- [ ] T003 [P] [US1] Add Streamlit AppTest coverage for the feedback form on an eligible reservation, the thank-you message, submitted feedback shown without a form on reopening, and no form for a future stay in `tests/acceptance/test_customer_feedback.py`.

### Implementation for User Story 1

- [ ] T004 [US1] Implement `can_leave_feedback`, `get_feedback`, and `submit_feedback` with `FeedbackError` in `src/cathotel/services/feedback.py`; look up the reservation by code, enforce eligibility and validation, store the trimmed review, and refuse a second feedback per reservation.
- [ ] T005 [US1] Add the feedback section to the "Manage reservation" flow in `src/cathotel/web.py` per `contracts/customer-ui.md`; show submitted feedback, or a 1–5 rating and 500-character review form for eligible reservations, delegating all rules to the feedback service.

**Checkpoint**: Customers can leave exactly one feedback for a finished stay.

---

## Phase 3: User Story 2 - Review Customer Feedback (Priority: P2)

**Goal**: Staff list all feedback from the CLI.

**Independent Test**: Store feedback, run `cathotel feedback list`, and verify each entry's code, stay dates, rating, review, and submission date; with no feedback verify `No feedback yet.`

### Tests for User Story 2

- [ ] T006 [P] [US2] Add Typer CLI integration tests for listing stored feedback and for the empty message in `tests/integration/test_feedback_cli.py`.

### Implementation for User Story 2

- [ ] T007 [US2] Implement `list_feedback` returning feedback with its reservation, newest first, in `src/cathotel/services/feedback.py`.
- [ ] T008 [US2] Add the `feedback list` command to `src/cathotel/cli.py` per `contracts/staff-cli.md`, using shared settings and the feedback service.

**Checkpoint**: Staff can read every stored feedback entry.

---

## Phase 4: Polish & Cross-Cutting Concerns

- [ ] T009 [P] Document leaving feedback and the `cathotel feedback list` command in `README.md`.
- [ ] T010 Run `uv run pytest` and validate the flows in `specs/002-stay-feedback/quickstart.md`.

---

## Dependencies & Execution Order

- **Foundational (Phase 1)**: T001 blocks both stories.
- **US1 (Phase 2)**: Depends on T001. T002–T003 can be written in parallel; T004 precedes T005.
- **US2 (Phase 3)**: Depends on T001 and on feedback existing (T004 for realistic data, though tests may insert rows directly). T007 precedes T008.
- **Polish (Phase 4)**: After the selected stories.

### Parallel Opportunities

- T002, T003, and T006 are tests in distinct files.
- T009 can be written alongside implementation.

## Implementation Strategy

1. Complete T001, then US1 (T002–T005) and stop for review: customers can leave feedback (MVP).
2. Add US2 (T006–T008) so staff can read it.
3. Finish with documentation and the full test run (T009–T010).

## Notes

- All feedback rules belong in `src/cathotel/services/feedback.py`; Streamlit and Typer remain thin adapters.
- Feedback is never edited or deleted by the application.
