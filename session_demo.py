from database import SessionLocal

db = SessionLocal()

try:
    print("Session created successfully!")

finally:
    db.close()
    print("Session closed!")