"""Database-backed shared request quotas."""
import hashlib,secrets,time
from fastapi import HTTPException
from .db import connection,execute
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def limit(key,maximum,window=60):
    now=int(time.time());k=digest(repr(key))
    with connection() as c:
        row=execute(c,'''INSERT INTO rate_limits(key,count,expires) VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET count=CASE WHEN rate_limits.expires<=? THEN 1 ELSE rate_limits.count+1 END,expires=CASE WHEN rate_limits.expires<=? THEN excluded.expires ELSE rate_limits.expires END WHERE rate_limits.expires<=? OR rate_limits.count<? RETURNING count''',(k,now+window,now,now,now,maximum)).fetchone()
        if not row:raise HTTPException(429,'Too many requests; retry later',headers={'Retry-After':str(window)})
        if secrets.randbelow(100)==0:execute(c,'DELETE FROM rate_limits WHERE expires<=?',(now,))
def client(request):return request.client.host if request.client else 'unknown'
