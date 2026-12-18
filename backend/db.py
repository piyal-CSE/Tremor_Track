"""Browser-scoped persistence. PostgreSQL/PostGIS or SQLite for local development."""
import os,sqlite3
from contextlib import contextmanager
DB=os.getenv('DATABASE_URL','')
@contextmanager
def connection():
    if DB:
        import psycopg
        from psycopg.rows import dict_row
        conn=psycopg.connect(DB,row_factory=dict_row)
    else:
        conn=sqlite3.connect(os.getenv('SQLITE_PATH','tremor.db'),timeout=15);conn.row_factory=sqlite3.Row
    try:
        yield conn;conn.commit()
    except BaseException:
        conn.rollback();raise
    finally:conn.close()
def execute(c,sql,args=()):return c.execute(sql.replace('?', '%s') if DB else sql,args)
def init():
    with connection() as c:
        if DB:c.execute('CREATE EXTENSION IF NOT EXISTS postgis')
        c.execute('CREATE TABLE IF NOT EXISTS subscriptions (id TEXT PRIMARY KEY, lat DOUBLE PRECISION NOT NULL, lon DOUBLE PRECISION NOT NULL, radius_km DOUBLE PRECISION NOT NULL, min_mag DOUBLE PRECISION NOT NULL, created BIGINT NOT NULL)')
        if DB:c.execute('ALTER TABLE subscriptions ADD COLUMN IF NOT EXISTS user_id TEXT')
        elif 'user_id' not in {r['name'] for r in c.execute('PRAGMA table_info(subscriptions)')}:c.execute('ALTER TABLE subscriptions ADD COLUMN user_id TEXT')
        c.execute('CREATE TABLE IF NOT EXISTS rate_limits (key TEXT PRIMARY KEY,count INTEGER NOT NULL,expires BIGINT NOT NULL)')
        c.execute('CREATE INDEX IF NOT EXISTS subscription_owner_idx ON subscriptions(user_id)')
        c.execute('CREATE TABLE IF NOT EXISTS alerts (subscription_id TEXT NOT NULL, event_id TEXT NOT NULL, event_time BIGINT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(subscription_id,event_id))')
        c.execute('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, event_time BIGINT NOT NULL, lat DOUBLE PRECISION NOT NULL, lon DOUBLE PRECISION NOT NULL, payload TEXT NOT NULL)')
        if DB:
            c.execute('CREATE INDEX IF NOT EXISTS event_geo_idx ON events USING GIST ((ST_SetSRID(ST_MakePoint(lon,lat),4326)::geography))')
        c.execute('CREATE INDEX IF NOT EXISTS event_time_idx ON events(event_time)')
