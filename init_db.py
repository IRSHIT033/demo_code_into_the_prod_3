"""
Initialize the database: create tables and materialized view.
Run this after starting the PostgreSQL container.
"""
from database import engine, Base, create_materialized_view
from sqlalchemy import inspect
import sys

# Import models so they are registered with Base.metadata
from models import Sale


def init_database():
    """Create all tables and materialized view"""
    try:
        print("Creating database tables...")
        
        # Create tables using connection to ensure proper commit
        with engine.begin() as conn:
            Base.metadata.create_all(bind=conn)
        
        # Verify table was created
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        if 'sales' not in tables:
            raise Exception("Sales table was not created successfully")
        
        print(f"Tables created successfully! (Found tables: {', '.join(tables)})")
        
        print("\nCreating materialized view...")
        create_materialized_view()
        print("\nDatabase initialization complete!")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    init_database()

