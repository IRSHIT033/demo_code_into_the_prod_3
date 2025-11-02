from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime
from sqlalchemy.sql import func
from database import Base


class Sale(Base):
    """Sales table model"""
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    sale_date = Column(Date, nullable=False, index=True)
    product_category = Column(String(100), nullable=False, index=True)
    product_name = Column(String(255), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    customer_id = Column(Integer, nullable=False)
    region = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Note: SaleSummary represents the materialized view structure
# but is NOT registered with Base to avoid table creation
# The view is created via SQL in database.py

# class SaleSummary(Base):
#     """Materialized view model (for reference, not used as a table)"""
#     __tablename__ = "sales_monthly_summary"
#     
#     month = Column(DateTime, primary_key=True)
#     product_category = Column(String(100), primary_key=True)
#     total_sales = Column(Integer)
#     total_revenue = Column(Numeric(12, 2))
#     avg_amount = Column(Numeric(10, 2))
#     min_amount = Column(Numeric(10, 2))
#     max_amount = Column(Numeric(10, 2))

