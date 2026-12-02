# Python to PostgreSQL ETL Pipeline

A lightweight Python script designed to ingest product feeds, validate and deduplicate records, and perform idempotent upserts into a PostgreSQL database.

## Features
- Data validation and deduplication before database writes
- Bulk `UPSERT` (`ON CONFLICT DO UPDATE`) using `psycopg2.extras.execute_values`
- Environment-based configuration for Linux server deployment (cron-ready)

## Quick Start
```bash
pip install -r requirements.txt
psql -U postgres -d app_db -f schema.sql
export DB_NAME=app_db DB_USER=postgres DB_PASSWORD=secret
python etl.py