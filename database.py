from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text, inspect
import os

# Database URL - default to local PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/materialized_views_demo"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()




def get_db():
    """Database dependency for FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_materialized_view():
    """
    Create the materialized view for optimized queries.
    This should be run after the database is initialized.
    """
    
    
    # Verify sales table exists first
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    if 'sales' not in tables:
        raise Exception("Cannot create materialized view: 'sales' table does not exist. Please create tables first.")
    
    db = SessionLocal()
    try:
        # Drop if exists (for re-creation)
        drop_query = text("""
            DROP MATERIALIZED VIEW IF EXISTS sales_monthly_summary CASCADE;
        """)
        db.execute(drop_query)
        db.commit()
        
        # Create materialized view
        create_query = text("""
            CREATE MATERIALIZED VIEW sales_monthly_summary AS
            SELECT 
                DATE_TRUNC('month', sale_date) as month,
                product_category,
                COUNT(*) as total_sales,
                SUM(amount) as total_revenue,
                AVG(amount) as avg_amount,
                MIN(amount) as min_amount,
                MAX(amount) as max_amount
            FROM sales
            GROUP BY DATE_TRUNC('month', sale_date), product_category;
        """)
        
        db.execute(create_query)
        
        # Create index on materialized view for faster queries
        index_query = text("""
            CREATE INDEX idx_sales_summary_month_category 
            ON sales_monthly_summary(month, product_category);
        """)
        db.execute(index_query)
        
        db.commit()
        print("Materialized view 'sales_monthly_summary' created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating materialized view: {e}")
        raise
    finally:
        db.close()

