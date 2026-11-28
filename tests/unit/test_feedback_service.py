from datetime import date

import pytest
from sqlmodel import Session, select

from cathotel.database import create_database_engine, create_db_and_tables
from cathotel.models import Feedback, Reservation, ReservationStatus
from cathotel.services.feedback import (
    FeedbackError,
    can_leave_feedback,
    get_feedback,
    list_feedback,
    submit_feedback,
)

DEPARTURE = date(2030, 3, 14)


@pytest.fixture
def session(tmp_path):
    engine = create_database_engine(tmp_path / "feedback.sqlite")
    create_db_and_tables(engine)
    with Session(engine) as db_session:
        yield db_session


def add_reservation(session, code="012345", status=ReservationStatus.ACTIVE):
    reservation = Reservation(
        code=code,
        arrival_date=date(2030, 3, 12),
        departure_date=DEPARTURE,
        cat_name="Mimi",
        breed="Tabby",
        is_social=True,
        daily_walks_required=False,
        status=status,
    )
    session.add(reservation)
    session.commit()
    session.refresh(reservation)
    return reservation


def submit(session, code="012-345", **overrides):
    values = {
        "rating": 5,
        "review": "Great care",
        "hotel_timezone": "UTC",
        "today": DEPARTURE,
    }
    values.update(overrides)
    return submit_feedback(session, code, **values)


def test_feedback_is_allowed_from_departure_date_for_active_reservations(session):
    reservation = add_reservation(session)

    assert not can_leave_feedback(reservation, hotel_timezone="UTC", today=date(2030, 3, 13))
    assert can_leave_feedback(reservation, hotel_timezone="UTC", today=DEPARTURE)
    assert can_leave_feedback(reservation, hotel_timezone="UTC", today=date(2030, 4, 1))

    reservation.status = ReservationStatus.CANCELLED
    assert not can_leave_feedback(reservation, hotel_timezone="UTC", today=DEPARTURE)


def test_submit_stores_trimmed_review_for_reservation(session):
    reservation = add_reservation(session)

    feedback = submit(session, rating=4, review="  Lovely stay  ")

    assert feedback.rating == 4
    assert feedback.review == "Lovely stay"
    assert get_feedback(session, reservation).id == feedback.id


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"today": date(2030, 3, 13)}, "after the stay"),
        ({"rating": None}, "rating"),
        ({"rating": 0}, "rating"),
        ({"rating": 6}, "rating"),
        ({"review": " \t"}, "review is required"),
        ({"review": "x" * 501}, "at most 500"),
    ],
)
def test_invalid_or_early_feedback_is_rejected(session, overrides, message):
    add_reservation(session)

    with pytest.raises(FeedbackError, match=message):
        submit(session, **overrides)

    assert session.exec(select(Feedback)).all() == []


def test_review_of_exactly_500_characters_is_accepted(session):
    add_reservation(session)

    assert len(submit(session, review="x" * 500).review) == 500


def test_cancelled_reservation_and_unknown_code_are_rejected(session):
    add_reservation(session, status=ReservationStatus.CANCELLED)

    with pytest.raises(FeedbackError, match="after the stay"):
        submit(session)
    with pytest.raises(FeedbackError, match="not found"):
        submit(session, code="999-999")


def test_second_feedback_for_reservation_is_refused_and_original_kept(session):
    add_reservation(session)
    submit(session, rating=5, review="First")

    with pytest.raises(FeedbackError, match="already submitted"):
        submit(session, rating=1, review="Second")

    stored = session.exec(select(Feedback)).one()
    assert (stored.rating, stored.review) == (5, "First")


def test_list_feedback_returns_entries_with_reservation_newest_first(session):
    add_reservation(session, code="111111")
    add_reservation(session, code="222222")
    submit(session, code="111-111", review="Older")
    submit(session, code="222-222", review="Newer")

    entries = list_feedback(session)

    assert [(feedback.review, reservation.code) for feedback, reservation in entries] == [
        ("Newer", "222222"),
        ("Older", "111111"),
    ]
