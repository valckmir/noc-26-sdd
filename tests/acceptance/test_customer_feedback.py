from datetime import date, timedelta
from pathlib import Path

from sqlmodel import Session, select
from streamlit.testing.v1 import AppTest

from cathotel.config import get_settings
from cathotel.database import create_database_engine, create_db_and_tables
from cathotel.models import Feedback, Reservation

APP_PATH = Path(__file__).parents[2] / "src" / "cathotel" / "web.py"


def open_reservation(tmp_path, monkeypatch, arrival, departure):
    database_path = tmp_path / "feedback.sqlite"
    engine = create_database_engine(database_path)
    create_db_and_tables(engine)
    with Session(engine) as session:
        session.add(
            Reservation(
                code="012345",
                arrival_date=arrival,
                departure_date=departure,
                cat_name="Mimi",
                breed="Tabby",
                is_social=True,
                daily_walks_required=False,
            )
        )
        session.commit()

    monkeypatch.setenv("DATABASE_PATH", str(database_path))
    monkeypatch.setenv("HOTEL_TIMEZONE", "UTC")
    get_settings.cache_clear()
    at = AppTest.from_file(str(APP_PATH), default_timeout=10).run()
    at.radio[0].set_value("Manage reservation").run()
    at.text_input[0].set_value("012-345")
    at.button[0].click().run()
    assert not at.exception
    return at, engine


def test_customer_can_leave_feedback_once_after_stay(tmp_path, monkeypatch):
    departure = date.today() - timedelta(days=1)
    at, engine = open_reservation(
        tmp_path, monkeypatch, departure - timedelta(days=2), departure
    )

    assert any(item.value == "Rate your stay" for item in at.subheader)
    at.radio[1].set_value(4)
    at.text_area[0].set_value("Mimi came home happy.")
    next(button for button in at.button if button.label == "Send feedback").click().run()

    assert not at.exception
    assert any("thank you" in item.value.lower() for item in at.success)
    assert any(item.value == "Your feedback" for item in at.subheader)
    assert not any(button.label == "Send feedback" for button in at.button)
    with Session(engine) as session:
        feedback = session.exec(select(Feedback)).one()
    assert (feedback.rating, feedback.review) == (4, "Mimi came home happy.")


def test_feedback_form_is_not_offered_before_departure(tmp_path, monkeypatch):
    arrival = date.today() + timedelta(days=3)
    at, _ = open_reservation(tmp_path, monkeypatch, arrival, arrival + timedelta(days=2))

    assert not any(item.value == "Rate your stay" for item in at.subheader)
    assert not any(button.label == "Send feedback" for button in at.button)
