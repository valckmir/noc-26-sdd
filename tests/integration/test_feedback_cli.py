from datetime import date

from sqlmodel import Session
from typer.testing import CliRunner

from cathotel import cli
from cathotel.config import Settings
from cathotel.database import create_database_engine, create_db_and_tables
from cathotel.models import Feedback, Reservation


runner = CliRunner()


def test_cli_lists_feedback_or_reports_none(tmp_path, monkeypatch):
    database_path = tmp_path / "staff.sqlite"
    monkeypatch.setattr(
        cli,
        "get_settings",
        lambda: Settings(database_path=database_path, hotel_timezone="UTC"),
    )

    result = runner.invoke(cli.app, ["feedback", "list"])

    assert result.exit_code == 0, result.output
    assert "No feedback yet." in result.output

    engine = create_database_engine(database_path)
    create_db_and_tables(engine)
    with Session(engine) as session:
        reservation = Reservation(
            code="012345",
            arrival_date=date(2030, 3, 12),
            departure_date=date(2030, 3, 14),
            cat_name="Mimi",
            breed="Tabby",
            is_social=True,
            daily_walks_required=False,
        )
        session.add(reservation)
        session.commit()
        session.add(
            Feedback(reservation_id=reservation.id, rating=5, review="Great\ncare")
        )
        session.commit()

    result = runner.invoke(cli.app, ["feedback", "list"])

    assert result.exit_code == 0, result.output
    lines = result.output.strip().splitlines()
    assert len(lines) == 1
    assert "012-345  2030-03-12 to 2030-03-14  5/5  Great care" in lines[0]
