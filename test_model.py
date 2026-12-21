from models.user import User

print("Table name:", User.__tablename__)

for column in User.__table__.columns:
    print(
        column.name,
        column.type,
        "Primary Key:", column.primary_key,
        "Nullable:", column.nullable
    )