from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from DB.database import base

engine = create_engine(base.DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

READ_ONLY_TABLES = {
    "show_user_info",
    "show_pantry",
    "recipe_with_rating",
    "show_user_created_recipes",
    "show_user_saved_recipes",
}

@event.listens_for(Session, "before_flush")
def prevent_readonly_writes(session, flush_context, instances):
    for obj in session.new | session.dirty | session.deleted:
        table = getattr(obj.__class__, "__tablename__", None)
        if table in READ_ONLY_TABLES:
            raise RuntimeError(f"Writes to read-only view '{table}' are not allowed")
