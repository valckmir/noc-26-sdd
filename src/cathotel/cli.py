from pathlib import Path

import typer
from sqlmodel import Session

from cathotel.config import get_settings
from cathotel.database import create_database_engine, create_db_and_tables
from cathotel.services.capacity import CapacityImportError, import_capacity_csv
from cathotel.services.feedback import list_feedback

app = typer.Typer()
capacity_app = typer.Typer()
app.add_typer(capacity_app, name="capacity")
feedback_app = typer.Typer()
app.add_typer(feedback_app, name="feedback")


@app.callback()
def main() -> None:
    pass


@capacity_app.command("import")
def import_capacity(path: Path) -> None:
    """Import daily room capacities from a CSV file."""
    try:
        settings = get_settings()
        engine = create_database_engine(settings.database_path)
        create_db_and_tables(engine)
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            with Session(engine) as session:
                imported = import_capacity_csv(session, file)
    except (OSError, CapacityImportError) as error:
        typer.echo(f"Capacity import failed: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Imported capacity for {imported} dates.")


@feedback_app.command("list")
def list_customer_feedback() -> None:
    """List customer feedback, newest first."""
    settings = get_settings()
    engine = create_database_engine(settings.database_path)
    create_db_and_tables(engine)
    with Session(engine) as session:
        entries = list_feedback(session)
    if not entries:
        typer.echo("No feedback yet.")
        return
    for feedback, reservation in entries:
        # Multi-line reviews are flattened to keep one feedback per output line.
        review = " ".join(feedback.review.split())
        typer.echo(
            f"{feedback.created_at.date()}  {reservation.display_code}  "
            f"{reservation.arrival_date} to {reservation.departure_date}  "
            f"{feedback.rating}/5  {review}"
        )


if __name__ == "__main__":
    app()
