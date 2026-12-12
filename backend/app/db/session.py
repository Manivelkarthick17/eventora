from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker


def create_db_engine(database_url: str) -> Engine:
    raise NotImplementedError


def create_session_factory(
    engine: Engine,
) -> sessionmaker[Session]:
    raise NotImplementedError
