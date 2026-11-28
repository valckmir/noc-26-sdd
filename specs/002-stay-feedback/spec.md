# Feature Specification: Customer Stay Feedback

**Feature Branch**: `002-stay-feedback`

**Created**: 2026-11-28

**Status**: Draft

**Input**: User description: "To better understand and improve customer satisfaction, we need to provide customers with a feedback form. The form should allow them to rate their experience and provide a short written review of the services received."

## Clarifications

### Session 2026-11-28

- Q: When should a customer be able to submit stay feedback? → A: Only for a non-cancelled reservation once its departure date has arrived in the facility's configured IANA timezone (`HOTEL_TIMEZONE`).
- Q: What rating scale should the feedback form use? → A: Whole-number rating from 1 to 5.
- Q: Is the short written review required, and how long can it be? → A: Required; non-empty after trimming and at most 500 characters.
- Q: How should staff read the collected feedback? → A: Through the existing staff command-line access path, with a command that lists feedback.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Leave Feedback for a Stay (Priority: P1)

As a cat owner with a reservation code, I want to rate my experience and write a
short review of the services my cat received, so that the hotel learns how
satisfied I am.

**Why this priority**: Collecting feedback is the core value of the feature;
without it there is nothing for staff to learn from.

**Independent Test**: Use the code of an active reservation whose departure date
has arrived, submit a rating and a review, and verify the feedback is stored for
that reservation and a thank-you message is shown.

**Acceptance Scenarios**:

1. **Given** an active reservation whose departure date has arrived and that has
   no feedback yet, **When** the customer opens it by its code, selects a rating
   from 1 to 5, writes a review, and submits, **Then** the feedback is saved and a
   thank-you message is shown.
2. **Given** the customer leaves the review empty, whitespace-only, or longer than
   500 characters, **When** they submit, **Then** the problem is identified and no
   feedback is saved.
3. **Given** a reservation that already has feedback, **When** the customer opens
   it by its code, **Then** the submitted feedback is shown and no form to submit
   or change feedback is offered.
4. **Given** a reservation whose departure date has not arrived yet, or a
   cancelled reservation, **When** the customer opens it by its code, **Then** no
   feedback form is offered and a direct submission is refused.

---

### User Story 2 - Review Customer Feedback (Priority: P2)

As a staff member, I want to read the submitted feedback, so that I can
understand customer satisfaction and improve the services.

**Why this priority**: Feedback improves satisfaction only when staff can read it;
it depends on feedback first being collected.

**Independent Test**: Store feedback for several reservations, run the staff CLI
feedback listing, and verify each entry shows its reservation code, stay
dates, rating, and review.

**Acceptance Scenarios**:

1. **Given** stored feedback, **When** staff list feedback, **Then** each entry
   shows the reservation code, stay dates, rating, review, and submission date.
2. **Given** no stored feedback, **When** staff list feedback, **Then** they are
   told that there is no feedback yet.

---

### Edge Cases

- Each reservation can receive at most one feedback; a second submission for the
  same reservation is refused and the original feedback is kept.
- Submitted feedback cannot be modified, matching the no-modification policy for
  reservations.
- Cancelled reservations cannot receive feedback.
- Feedback becomes possible on the departure date itself, determined in the
  facility's configured IANA timezone (`HOTEL_TIMEZONE`); before that date it is
  refused.
- An unknown or invalid reservation code discloses nothing, as in reservation
  lookup.
- Empty or whitespace-only reviews are invalid; surrounding whitespace is trimmed
  before the 500-character limit is checked.
- A rating outside the whole numbers 1 to 5 is invalid.
- No external notification is sent when feedback is submitted.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST let a customer leave feedback for a reservation
  identified by its reservation code, without registration or login.
- **FR-002**: Feedback MUST consist of a required whole-number rating from 1 to 5
  and a required written review that is non-empty after trimming and at most 500
  characters long.
- **FR-003**: The system MUST accept feedback only for a reservation that is not
  cancelled and whose departure date is on or before the current date in the
  facility's configured IANA timezone (`HOTEL_TIMEZONE`).
- **FR-004**: The system MUST accept at most one feedback per reservation and
  MUST NOT allow feedback to be modified after submission.
- **FR-005**: The system MUST show the customer the outcome of a submission in
  the application, and show previously submitted feedback when the reservation
  is opened again.
- **FR-006**: Through the separate staff access path, staff MUST be able to list
  all submitted feedback with its reservation code, stay dates, rating, review,
  and submission date. The customer-facing application MUST NOT expose other
  customers' feedback or a staff feedback listing.
- **FR-007**: The system MUST NOT send external notifications about feedback.

### Key Entities *(include if feature involves data)*

- **Feedback**: A customer's rating (1–5) and written review of one reservation's
  stay, with the date it was submitted. Each reservation has at most one
  feedback.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In acceptance testing, a customer can submit feedback for an
  eligible stay using only the reservation code, in a single form submission.
- **SC-002**: All tested invalid submissions (missing rating, invalid review,
  ineligible or cancelled reservation, second submission) are refused without
  storing or changing feedback.
- **SC-003**: Staff can see every stored feedback entry, with its rating and
  review, in one listing.

## Assumptions

- The reservation code remains the sole customer credential, so feedback is
  reached through the existing reservation lookup.
- One reservation describes one cat's stay, so one feedback per reservation is
  sufficient.
- A 1–5 rating is the common, easily understood satisfaction scale.
- The staff access path is the same environment-protected command-line access
  used for capacity import; no separate staff authentication is added.
- Feedback is anonymous apart from its link to the reservation; no customer
  contact details are collected.
- Feedback analytics, replies to customers, and public display of reviews are out
  of scope.
