from dotenv import load_dotenv
load_dotenv()

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


# Default to mysql service for Docker
import socket

# Default to mysql service (Docker standard)
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://agent:agentpass@mysql:3306/agentdb")

try:
    # Try to resolve 'mysql' host to see if we are in Docker network
    socket.gethostbyname("mysql")
    print("[INFO] Resolved 'mysql' host. Running in Docker mode.")
except socket.gaierror:
    # If failed, assume we are running locally and need to access mapped port
    print("[INFO] Could not resolve 'mysql'. Switching to Localhost (Port 3307 fallback).")
    if "@mysql:" in DATABASE_URL:
         DATABASE_URL = DATABASE_URL.replace("@mysql:3306", "@127.0.0.1:3307").replace("@mysql:", "@127.0.0.1:3307")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
