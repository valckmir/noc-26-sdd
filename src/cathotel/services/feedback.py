from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from cathotel.models import Feedback, Reservation, ReservationStatus
from cathotel.services.dates import facility_today
from cathotel.services.reservations import get_reservation

MAX_REVIEW_LENGTH = 500


class FeedbackError(ValueError):
    pass


def can_leave_feedback(
    reservation: Reservation,
    *,
    hotel_timezone: str,
    today: date | None = None,
) -> bool:
    current_date = today or facility_today(hotel_timezone)
    return (
        reservation.status == ReservationStatus.ACTIVE
        and reservation.departure_date <= current_date
    )


def get_feedback(session: Session, reservation: Reservation) -> Feedback | None:
    return session.exec(
        select(Feedback).where(Feedback.reservation_id == reservation.id)
    ).first()


def submit_feedback(
    session: Session,
    code: str,
    *,
    rating: int | None,
    review: str,
    hotel_timezone: str,
    today: date | None = None,
) -> Feedback:
    reservation = get_reservation(session, code)
    if reservation is None:
        raise FeedbackError("reservation code was not found")
    if not can_leave_feedback(reservation, hotel_timezone=hotel_timezone, today=today):
        raise FeedbackError("feedback can be left only after the stay has ended")
    if not isinstance(rating, int) or not 1 <= rating <= 5:
        raise FeedbackError("rating must be a whole number from 1 to 5")
    clean_review = review.strip()
    if not clean_review:
        raise FeedbackError("review is required")
    if len(clean_review) > MAX_REVIEW_LENGTH:
        raise FeedbackError(f"review must be at most {MAX_REVIEW_LENGTH} characters")

    feedback = Feedback(reservation_id=reservation.id, rating=rating, review=clean_review)
    session.add(feedback)
    try:
        session.commit()
    except IntegrityError as error:
        # The unique reservation_id also covers two submissions racing each other.
        session.rollback()
        raise FeedbackError("feedback was already submitted for this reservation") from error
    session.refresh(feedback)
    return feedback


def list_feedback(session: Session) -> list[tuple[Feedback, Reservation]]:
    return list(
        session.exec(
            select(Feedback, Reservation)
            .join(Reservation)
            .order_by(Feedback.id.desc())
        ).all()
    )
