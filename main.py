from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import time
from datetime import datetime
from sqlalchemy import text
from database import get_db
# Models imported for reference (not directly used in this file)
# We use raw SQL queries instead of ORM for direct control

app = FastAPI(
    title="Materialized Views Demo",
    description="Demonstrating the performance benefits of materialized views in PostgreSQL",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Materialized Views Performance Demo",
        "endpoints": {
            "slow_query": "/api/slow-query",
            "fast_query": "/api/fast-query",
            "refresh_view": "/api/refresh-view",
            "stats": "/api/stats"
        }
    }


@app.get("/api/slow-query")
async def slow_query():
    """
    Slow query that aggregates data directly from the sales table.
    This demonstrates the performance impact of querying millions of rows.
    """
    start_time = time.time()
    
    try:
        db = next(get_db())
        
        # Complex aggregation query on raw data
        query = text("""
            SELECT 
                DATE_TRUNC('month', sale_date) as month,
                product_category,
                COUNT(*) as total_sales,
                SUM(amount) as total_revenue,
                AVG(amount) as avg_amount,
                MIN(amount) as min_amount,
                MAX(amount) as max_amount
            FROM sales
            WHERE sale_date >= CURRENT_DATE - INTERVAL '12 months'
            GROUP BY DATE_TRUNC('month', sale_date), product_category
            ORDER BY month DESC, total_revenue DESC
        """)
        
        result = db.execute(query)
        rows = result.fetchall()
        
        execution_time = time.time() - start_time
        
        # Format results
        data = []
        for row in rows:
            data.append({
                "month": row[0].isoformat() if row[0] else None,
                "product_category": row[1],
                "total_sales": row[2],
                "total_revenue": float(row[3]),
                "avg_amount": float(row[4]),
                "min_amount": float(row[5]),
                "max_amount": float(row[6])
            })
        
        return JSONResponse(content={
            "query_type": "slow_query",
            "execution_time_seconds": round(execution_time, 3),
            "rows_returned": len(data),
            "message": "This query scans millions of rows from the sales table",
            "data": data
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@app.get("/api/fast-query")
async def fast_query():
    """
    Fast query that uses a materialized view.
    This demonstrates the performance benefits of pre-computed aggregations.
    """
    start_time = time.time()
    
    try:
        db = next(get_db())
        
        # Simple query on materialized view (pre-computed data)
        query = text("""
            SELECT 
                month,
                product_category,
                total_sales,
                total_revenue,
                avg_amount,
                min_amount,
                max_amount
            FROM sales_monthly_summary
            ORDER BY month DESC, total_revenue DESC
        """)
        
        result = db.execute(query)
        rows = result.fetchall()
        
        execution_time = time.time() - start_time
        
        # Format results
        data = []
        for row in rows:
            data.append({
                "month": row[0].isoformat() if row[0] else None,
                "product_category": row[1],
                "total_sales": row[2],
                "total_revenue": float(row[3]),
                "avg_amount": float(row[4]),
                "min_amount": float(row[5]),
                "max_amount": float(row[6])
            })
        
        return JSONResponse(content={
            "query_type": "fast_query",
            "execution_time_seconds": round(execution_time, 3),
            "rows_returned": len(data),
            "message": "This query reads from a materialized view (pre-computed)",
            "data": data
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@app.post("/api/refresh-view")
async def refresh_view():
    """
    Refresh the materialized view to update it with latest data.
    This is typically done periodically (e.g., daily, hourly) depending on needs.
    """
    start_time = time.time()
    
    try:
        db = next(get_db())
        
        # Refresh the materialized view
        refresh_query = text("REFRESH MATERIALIZED VIEW sales_monthly_summary")
        db.execute(refresh_query)
        db.commit()
        
        execution_time = time.time() - start_time
        
        return JSONResponse(content={
            "message": "Materialized view refreshed successfully",
            "refresh_time_seconds": round(execution_time, 3),
            "note": "View is now updated with latest data from sales table"
        })
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@app.get("/api/stats")
async def stats():
    """
    Get statistics about the database: total records and view status.
    """
    try:
        db = next(get_db())
        
        # Count total sales records
        count_query = text("SELECT COUNT(*) FROM sales")
        total_records = db.execute(count_query).scalar()
        
        # Count records in materialized view
        view_count_query = text("SELECT COUNT(*) FROM sales_monthly_summary")
        view_records = db.execute(view_count_query).scalar()
        
        # Get date range
        date_range_query = text("""
            SELECT 
                MIN(sale_date) as min_date,
                MAX(sale_date) as max_date
            FROM sales
        """)
        date_result = db.execute(date_range_query).fetchone()
        
        return JSONResponse(content={
            "total_sales_records": total_records,
            "materialized_view_records": view_records,
            "date_range": {
                "min_date": date_result[0].isoformat() if date_result[0] else None,
                "max_date": date_result[1].isoformat() if date_result[1] else None
            },
            "performance_tip": "Use /api/slow-query and /api/fast-query to compare performance"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

