
from backend.app.database import engine, Base
from backend.app import models

def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("BolHisab database initialized successfully!")

    print("\nCreated tables:")
    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    initialize_database()
