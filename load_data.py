"""
Script to generate and load millions of sales records into PostgreSQL.
This demonstrates the data volume that makes materialized views beneficial.
"""
import random
from datetime import datetime, timedelta
from sqlalchemy import text, insert
from database import SessionLocal
from models import Sale
import sys

# Categories and products for realistic data
PRODUCT_CATEGORIES = [
    "Electronics", "Clothing", "Food & Beverage", "Books", 
    "Home & Garden", "Sports", "Toys", "Automotive", 
    "Health & Beauty", "Pet Supplies"
]

PRODUCTS_BY_CATEGORY = {
    "Electronics": ["Laptop", "Smartphone", "Tablet", "Headphones", "Smartwatch"],
    "Clothing": ["T-Shirt", "Jeans", "Sneakers", "Jacket", "Dress"],
    "Food & Beverage": ["Coffee", "Snacks", "Beverage", "Frozen Food", "Candy"],
    "Books": ["Novel", "Textbook", "Cookbook", "Magazine", "Comic"],
    "Home & Garden": ["Tool", "Furniture", "Lighting", "Decor", "Garden Tool"],
    "Sports": ["Basketball", "Running Shoes", "Yoga Mat", "Dumbbells", "Bicycle"],
    "Toys": ["Action Figure", "Board Game", "Puzzle", "RC Car", "Lego"],
    "Automotive": ["Car Battery", "Tire", "Oil Filter", "Brake Pad", "Headlight"],
    "Health & Beauty": ["Shampoo", "Lotion", "Makeup", "Vitamins", "Perfume"],
    "Pet Supplies": ["Dog Food", "Cat Litter", "Toy", "Leash", "Bed"]
}

REGIONS = ["North", "South", "East", "West", "Central"]


def generate_random_date(start_date, end_date):
    """Generate a random date between start and end"""
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randrange(days_between)
    return start_date + timedelta(days=random_days)


def generate_sales_record(start_date, end_date):
    """Generate a single random sales record"""
    category = random.choice(PRODUCT_CATEGORIES)
    product = random.choice(PRODUCTS_BY_CATEGORY[category])
    
    return {
        "sale_date": generate_random_date(start_date, end_date),
        "product_category": category,
        "product_name": product,
        "amount": round(random.uniform(10.0, 1000.0), 2),
        "customer_id": random.randint(1, 50000),
        "region": random.choice(REGIONS)
    }


def load_data_in_batches(total_records=1000000, batch_size=10000):
    """
    Load data in batches for efficient insertion.
    
    Args:
        total_records: Total number of records to generate
        batch_size: Number of records per batch insert
    """
    db = SessionLocal()
    
    try:
        # Generate date range for last 2 years
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=730)
        
        print(f"Generating {total_records:,} sales records...")
        print(f"Date range: {start_date} to {end_date}")
        print(f"Batch size: {batch_size:,}\n")
        
        num_batches = (total_records // batch_size) + (1 if total_records % batch_size else 0)
        
        for batch_num in range(num_batches):
            remaining = total_records - (batch_num * batch_size)
            current_batch_size = min(batch_size, remaining)
            
            if current_batch_size == 0:
                break
            
            # Generate batch data
            records = []
            for _ in range(current_batch_size):
                record = generate_sales_record(start_date, end_date)
                records.append(record)
            
            # Bulk insert using SQLAlchemy Core for efficient insertion
            stmt = insert(Sale).values(records)
            db.execute(stmt)
            db.commit()
            
            progress = ((batch_num + 1) * batch_size) if (batch_num + 1) * batch_size < total_records else total_records
            print(f"Inserted batch {batch_num + 1}/{num_batches} ({progress:,}/{total_records:,} records)")
        
        print(f"\n✅ Successfully loaded {total_records:,} records!")
        print("\n💡 Tip: Refresh the materialized view after loading data:")
        print("   POST http://localhost:8000/api/refresh-view")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error loading data: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Load sales data into PostgreSQL")
    parser.add_argument(
        "--records",
        type=int,
        default=1000000,
        help="Number of records to generate (default: 1,000,000)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10000,
        help="Batch size for inserts (default: 10,000)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Sales Data Loader")
    print("=" * 60)
    load_data_in_batches(args.records, args.batch_size)

