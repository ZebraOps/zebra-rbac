from app.db.session import engine, Base
import app.models  # noqa: F401 — ensure all ORM models are registered on Base.metadata


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
