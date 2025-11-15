from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base
import datetime

# --------------------------------------------------------------------
# 🗄️ DATABASE CONFIGURATION
# --------------------------------------------------------------------
# Using SQLite (file-based) for simplicity.
# A file named 'database.db' will be created automatically in your backend folder.

DATABASE_URL = "sqlite:///./database.db"

# --------------------------------------------------------------------
# ⚙️ ENGINE & SESSION SETUP
# --------------------------------------------------------------------
# The engine is the interface to the database.
# `check_same_thread=False` is required for SQLite to allow access from multiple threads.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# SessionLocal is used to create new database sessions.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all table models.
Base = declarative_base()

# --------------------------------------------------------------------
# 👤 USER MODEL
# --------------------------------------------------------------------
class User(Base):
    """
    Represents a user in the system.
    Each user can have multiple prediction records.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    # Relationship: One user → Many predictions
    predictions = relationship("Prediction", back_populates="owner")

# --------------------------------------------------------------------
# 🧠 PREDICTION MODEL
# --------------------------------------------------------------------
class Prediction(Base):
    """
    Stores information about a single prediction made by a user.
    """
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    # Foreign key linking to the user who made the prediction
    owner_id = Column(Integer, ForeignKey("users.id"))

    # Relationship: Many predictions → One user
    owner = relationship("User", back_populates="predictions")

# --------------------------------------------------------------------
# 🧩 DATABASE SESSION DEPENDENCY
# --------------------------------------------------------------------
def get_db():
    """
    Dependency that provides a new database session for each request
    and ensures it’s properly closed afterward.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
