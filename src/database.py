from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

# Fetch the database URL from configurations
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./safety_sentinel.db")

# Initialize the SQLAlchemy connection engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create a session factory to interact with the database tables
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class which our database tables will inherit
Base = declarative_base()

class SafetyViolationLog(Base):
    """
    The Relational Database Schema to track safety infractions.
    """
    __tablename__ = "safety_violations"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    employee_name = Column(String, default="Unknown Worker", nullable=False)
    violation_type = Column(String, nullable=False)  # e.g., "Missing Helmet", "Missing Mask"
    resolved = Column(Boolean, default=False)        # Supervisor can toggle this when action is taken

def init_db():
    """
    Creates the tables inside the database file if they do not exist.
    """
    Base.metadata.create_all(bind=engine)