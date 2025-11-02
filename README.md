# Materialized Views Performance Demo

This project demonstrates how **PostgreSQL Materialized Views** can dramatically improve query performance in FastAPI applications when dealing with large datasets.

## 🎯 What This Demo Shows

- **Slow Query**: Aggregating data directly from millions of records in the `sales` table
- **Fast Query**: Querying pre-computed aggregations from a materialized view
- Performance comparison showing 10-100x speed improvements

## 🏗️ Architecture

```
FastAPI App
    ↓
PostgreSQL (Docker)
    ├── sales table (millions of rows)
    └── sales_monthly_summary (materialized view - pre-computed aggregations)
```

## 🚀 Quick Start

### 1. Start PostgreSQL

```bash
docker-compose up -d
```

Wait a few seconds for PostgreSQL to be ready.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize Database

```bash
python init_db.py
```

This creates:

- `sales` table
- `sales_monthly_summary` materialized view

### 4. Load Sample Data

**For demonstration (1 million records - takes a few minutes):**

```bash
python load_data.py
```

**For faster testing (100k records):**

```bash
python load_data.py --records 100000
```

**For more realistic demo (10 million records):**

```bash
python load_data.py --records 10000000
```

### 5. Start FastAPI Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## 📊 API Endpoints

### Compare Query Performance

1. **Slow Query** (raw data):

   ```bash
   curl http://localhost:8000/api/slow-query
   ```

   This query scans millions of rows and performs aggregations on the fly.

2. **Fast Query** (materialized view):
   ```bash
   curl http://localhost:8000/api/fast-query
   ```
   This query reads from pre-computed data in the materialized view.

### Other Endpoints

- `GET /` - API documentation and available endpoints
- `GET /api/stats` - Database statistics (total records, date ranges)
- `POST /api/refresh-view` - Refresh the materialized view with latest data

## 📈 Expected Performance Results

With **1 million records**:

- **Slow Query**: ~0.5-2 seconds (varies based on hardware)
- **Fast Query**: ~0.001-0.01 seconds (10-200x faster!)

With **10 million records**:

- **Slow Query**: ~5-20 seconds
- **Fast Query**: ~0.001-0.01 seconds (500-2000x faster!)

## 💡 How Materialized Views Work

### The Problem

```sql
-- Slow: Scans millions of rows every time
SELECT
    DATE_TRUNC('month', sale_date) as month,
    product_category,
    COUNT(*) as total_sales,
    SUM(amount) as total_revenue
FROM sales
WHERE sale_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY DATE_TRUNC('month', sale_date), product_category;
```

### The Solution

```sql
-- 1. Create materialized view (run once or periodically)
CREATE MATERIALIZED VIEW sales_monthly_summary AS
SELECT
    DATE_TRUNC('month', sale_date) as month,
    product_category,
    COUNT(*) as total_sales,
    SUM(amount) as total_revenue,
    AVG(amount) as avg_amount
FROM sales
GROUP BY DATE_TRUNC('month', sale_date), product_category;

-- 2. Fast query (reads pre-computed data)
SELECT * FROM sales_monthly_summary
ORDER BY month DESC;
```

### Refresh Strategy

Materialized views store **snapshots** of data. When new data is added:

```bash
# Refresh the view (takes a few seconds to rebuild)
curl -X POST http://localhost:8000/api/refresh-view
```

**Refresh strategies:**

- **On-demand**: Refresh when needed (this demo)
- **Scheduled**: Refresh daily/hourly via cron
- **Concurrent**: Use `REFRESH MATERIALIZED VIEW CONCURRENTLY` for zero-downtime

## 🔧 Project Structure

```
.
├── main.py              # FastAPI app with slow/fast query endpoints
├── database.py          # Database connection and materialized view setup
├── models.py            # SQLAlchemy models
├── init_db.py           # Initialize database tables and views
├── load_data.py         # Generate and load millions of records
├── docker-compose.yml   # PostgreSQL container setup
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## 🎥 Video Demo Script

1. **Introduction** (30s)

   - Show the problem: querying millions of records is slow
   - Introduce materialized views as a solution

2. **Setup** (1min)

   - Start PostgreSQL: `docker-compose up -d`
   - Initialize database: `python init_db.py`
   - Load data: `python load_data.py --records 1000000`

3. **Slow Query Demo** (1min)

   - Show `/api/slow-query` endpoint
   - Explain it scans millions of rows
   - Note the execution time (e.g., 1.5 seconds)

4. **Fast Query Demo** (1min)

   - Show `/api/fast-query` endpoint
   - Explain it reads from materialized view
   - Show execution time (e.g., 0.008 seconds)
   - Highlight the 100-1000x speedup!

5. **How It Works** (1min)

   - Show the SQL for creating materialized view
   - Explain refresh mechanism
   - Discuss when to use materialized views

6. **Conclusion** (30s)
   - Summary: Materialized views pre-compute expensive aggregations
   - Trade-off: Slightly stale data for massive performance gains
   - Use case: Analytics dashboards, reporting, data warehousing

## 🔍 Key Takeaways

✅ **Materialized Views are perfect for:**

- Analytics and reporting queries
- Dashboards that show aggregated data
- Data warehousing scenarios
- Queries that are expensive but run frequently

⚠️ **Trade-offs:**

- Data is a snapshot (not real-time)
- Requires periodic refresh
- Uses additional storage space

## 🛠️ Troubleshooting

**PostgreSQL connection error:**

- Ensure Docker container is running: `docker-compose ps`
- Check logs: `docker-compose logs postgres`

**Slow data loading:**

- Reduce batch size: `python load_data.py --batch-size 5000`
- Use fewer records for testing: `python load_data.py --records 100000`

**Materialized view not found:**

- Re-run: `python init_db.py`

## 📚 Learn More

- [PostgreSQL Materialized Views Documentation](https://www.postgresql.org/docs/current/sql-creatematerializedview.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

---

**Happy querying! 🚀**
